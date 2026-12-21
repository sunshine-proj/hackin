import "@xterm/xterm/css/xterm.css";
import { FitAddon } from "@xterm/addon-fit";
import { Terminal as XTerm } from "@xterm/xterm";
import { useEffect, useRef, useState } from "react";

// The server refuses messages over 64 KiB, so large pastes are split.
const MAX_INPUT_CHARS = 16_000;

/** A terminal in the player's running lab. */
export default function Terminal({ instanceId }: { instanceId: string }) {
  const container = useRef<HTMLDivElement>(null);
  const [closed, setClosed] = useState(false);
  const [attempt, setAttempt] = useState(0);

  // biome-ignore lint/correctness/useExhaustiveDependencies: a new attempt reconnects.
  useEffect(() => {
    if (!container.current) return;
    setClosed(false);
    const terminal = new XTerm({
      cursorBlink: true,
      screenReaderMode: true,
      scrollback: 2000,
      // Output comes from an untrusted lab, so links in it are never opened.
      linkHandler: { activate: () => {} },
    });
    const fit = new FitAddon();
    terminal.loadAddon(fit);
    terminal.open(container.current);
    // Let Shift+Tab move the focus out, so that keyboard users are not trapped.
    terminal.attachCustomKeyEventHandler((event) => !(event.key === "Tab" && event.shiftKey));

    const scheme = window.location.protocol === "https:" ? "wss" : "ws";
    const url = `${scheme}://${window.location.host}/api/instances/${instanceId}/terminal`;
    const socket = new WebSocket(url);
    socket.binaryType = "arraybuffer";
    const encoder = new TextEncoder();

    function sendSize() {
      if (socket.readyState !== WebSocket.OPEN) return;
      const { cols, rows } = terminal;
      socket.send(JSON.stringify({ type: "resize", cols, rows }));
    }

    socket.onopen = () => {
      fit.fit();
      sendSize();
      terminal.focus();
    };
    socket.onmessage = (event: MessageEvent<ArrayBuffer>) => {
      terminal.write(new Uint8Array(event.data));
    };
    socket.onclose = () => setClosed(true);
    terminal.onResize(sendSize);
    terminal.onData((data) => {
      if (socket.readyState !== WebSocket.OPEN) return;
      for (let start = 0; start < data.length; start += MAX_INPUT_CHARS) {
        socket.send(encoder.encode(data.slice(start, start + MAX_INPUT_CHARS)));
      }
    });
    const observer = new ResizeObserver(() => fit.fit());
    observer.observe(container.current);

    return () => {
      observer.disconnect();
      socket.onclose = null;
      socket.close();
      terminal.dispose();
    };
  }, [instanceId, attempt]);

  return (
    <section aria-label="Terminal">
      <p className="meta">Press Shift+Tab to leave the terminal with the keyboard.</p>
      <div className="terminal-frame" ref={container} />
      <p role="status">{closed && "The terminal is disconnected."}</p>
      {closed && (
        <button type="button" onClick={() => setAttempt(attempt + 1)}>
          Reconnect
        </button>
      )}
    </section>
  );
}
