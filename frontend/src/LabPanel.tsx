import { lazy, Suspense, useCallback, useContext, useEffect, useState } from "react";
import { Link } from "react-router";
import {
  ApiError,
  changeInstance,
  fetchInstance,
  fetchInstances,
  type Instance,
  type InstanceState,
  startInstance,
} from "./api";
import { SessionContext } from "./session";
import { LoadError } from "./ui";
import { useLoad } from "./useLoad";

// Loaded only when needed, because the terminal emulator is large.
const Terminal = lazy(() => import("./Terminal"));

const STATUS: Record<InstanceState, string> = {
  starting: "Starting. This can take a minute the first time.",
  running: "Running",
  stopping: "Stopping…",
  stopped: "Stopped",
  failed: "Failed to start",
  expired: "Ended because its time ran out",
};

const POLL_MS: Partial<Record<InstanceState, number>> = {
  starting: 1500,
  running: 10_000,
  stopping: 1500,
};

interface LabPanelProps {
  challengeId: string;
  /** Receives this challenge's lab, or null, whenever it changes. */
  onChange: (instance: Instance | null) => void;
}

export function LabPanel({ challengeId, onChange }: LabPanelProps) {
  const [active, reload] = useLoad(fetchInstances);

  return (
    <section className="lab" aria-labelledby="lab-heading">
      <h2 id="lab-heading">Lab</h2>
      {active.kind === "loading" && <p role="status">Checking for a lab…</p>}
      {active.kind === "error" && <LoadError message={active.message} onRetry={reload} />}
      {active.kind === "loaded" && (
        <Lab challengeId={challengeId} active={active.data[0] ?? null} onChange={onChange} />
      )}
    </section>
  );
}

/** Controls for one lab. `active` is the player's active lab, if any, for any challenge. */
function Lab({ challengeId, active, onChange }: LabPanelProps & { active: Instance | null }) {
  const [instance, setInstance] = useState(active);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const { onExpired } = useContext(SessionContext);

  const run = useCallback(
    async (action: () => Promise<Instance>) => {
      try {
        setInstance(await action());
        setMessage("");
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) onExpired();
        else
          setMessage(error instanceof ApiError ? error.message : "The API could not be reached.");
      }
    },
    [onExpired],
  );

  useEffect(() => {
    onChange(instance?.challenge_id === challengeId ? instance : null);
  }, [instance, challengeId, onChange]);

  useEffect(() => {
    const delay = instance && POLL_MS[instance.state];
    if (!instance || !delay) return;
    let cancelled = false;
    // An interval keeps polling after a failed request, unlike a timeout per response.
    const timer = setInterval(() => {
      fetchInstance(instance.id).then(
        (latest) => {
          if (!cancelled) setInstance(latest);
        },
        (error: unknown) => {
          if (!cancelled && error instanceof ApiError && error.status === 401) onExpired();
        },
      );
    }, delay);
    return () => {
      cancelled = true;
      clearInterval(timer);
    };
  }, [instance, onExpired]);

  async function act(action: () => Promise<Instance>) {
    setBusy(true);
    await run(action);
    setBusy(false);
  }

  const isActive = instance !== null && POLL_MS[instance.state] !== undefined;
  if (instance && isActive && instance.challenge_id !== challengeId) {
    return (
      <p>
        Your lab for{" "}
        <Link to={`/challenges/${instance.challenge_id}`}>{instance.challenge_name}</Link> is still
        active. Stop it before starting this one.
      </p>
    );
  }

  const running = instance?.state === "running";
  return (
    <>
      <p role="status">
        {instance ? STATUS[instance.state] : "Not started"}
        {instance?.error && `: ${instance.error}`}
        {running && instance.expires_at && ` until ${formatTime(instance.expires_at)}`}
      </p>
      {running && instance.url && (
        <p>
          <a href={instance.url} target="_blank" rel="noopener noreferrer">
            Open the lab
          </a>{" "}
          in a new tab: <code>{instance.url}</code>
        </p>
      )}
      <div className="actions">
        {isActive ? (
          <>
            <button
              type="button"
              disabled={busy || instance.state === "stopping"}
              onClick={() => void act(() => changeInstance(instance.id, "stop"))}
            >
              Stop
            </button>
            <button
              type="button"
              disabled={busy || !running}
              onClick={() => void act(() => changeInstance(instance.id, "reset"))}
            >
              Reset
            </button>
          </>
        ) : (
          <button
            type="button"
            disabled={busy}
            onClick={() => void act(() => startInstance(challengeId))}
          >
            Start
          </button>
        )}
      </div>
      <p role="alert">{message}</p>
      {running && instance.access === "terminal" && (
        <Suspense fallback={<p role="status">Loading the terminal…</p>}>
          <Terminal instanceId={instance.id} />
        </Suspense>
      )}
    </>
  );
}

function formatTime(value: string): string {
  return new Date(value).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}
