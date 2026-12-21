import { fetchHealth } from "../api";
import { LoadError, label } from "../ui";
import { useLoad } from "../useLoad";

export function StatusPage() {
  const [state, reload] = useLoad(fetchHealth);

  return (
    <>
      <h1>Platform status</h1>
      {state.kind === "loading" && <p role="status">Checking services…</p>}
      {state.kind === "error" && <LoadError message={state.message} onRetry={reload} />}
      {state.kind === "loaded" && (
        <>
          <p role="status">
            {state.data.status === "ok"
              ? "All services are running."
              : "Some services are unavailable."}
          </p>
          <ul>
            {Object.entries(state.data.components).map(([name, status]) => (
              <li key={name}>
                {label(name)}: {status}
              </li>
            ))}
          </ul>
          <button type="button" onClick={reload}>
            Check again
          </button>
        </>
      )}
    </>
  );
}
