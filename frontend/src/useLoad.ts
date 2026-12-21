import { useCallback, useContext, useEffect, useRef, useState } from "react";
import { ApiError } from "./api";
import { SessionContext } from "./session";

export type LoadState<T> =
  | { kind: "loading" }
  | { kind: "error"; status: number | null; message: string }
  | { kind: "loaded"; data: T };

/**
 * Load data when the component mounts and whenever `load` changes, so pass a
 * stable function. An expired session returns the user to the sign-in page.
 */
export function useLoad<T>(load: () => Promise<T>): [LoadState<T>, () => void] {
  const [state, setState] = useState<LoadState<T>>({ kind: "loading" });
  const { onExpired } = useContext(SessionContext);
  const latest = useRef(0);

  const run = useCallback(async () => {
    const id = ++latest.current;
    setState({ kind: "loading" });
    try {
      const data = await load();
      if (id === latest.current) setState({ kind: "loaded", data });
    } catch (error) {
      if (id !== latest.current) return;
      if (error instanceof ApiError && error.status === 401) {
        onExpired();
      } else if (error instanceof ApiError) {
        setState({ kind: "error", status: error.status, message: error.message });
      } else {
        setState({ kind: "error", status: null, message: "The API could not be reached." });
      }
    }
  }, [load, onExpired]);

  useEffect(() => {
    void run();
    return () => {
      latest.current++;
    };
  }, [run]);

  return [state, () => void run()];
}
