import { useCallback, useEffect, useState } from "react";
import { fetchHealth, type HealthReport } from "./api";

type HealthState =
  { kind: "loading" } | { kind: "error" } | { kind: "loaded"; report: HealthReport };

export function App() {
  const [health, setHealth] = useState<HealthState>({ kind: "loading" });

  const load = useCallback(async (signal?: AbortSignal) => {
    setHealth({ kind: "loading" });
    try {
      const report = await fetchHealth(signal);
      if (!signal?.aborted) setHealth({ kind: "loaded", report });
    } catch {
      if (!signal?.aborted) setHealth({ kind: "error" });
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void load(controller.signal);
    return () => controller.abort();
  }, [load]);

  return (
    <main>
      <h1>Hackin</h1>
      <p>A local cybersecurity training platform. Challenges are not available yet.</p>
      <section aria-labelledby="status-heading">
        <h2 id="status-heading">Platform status</h2>
        <div aria-live="polite">
          <HealthDetails health={health} />
        </div>
        <button type="button" onClick={() => void load()} disabled={health.kind === "loading"}>
          Check again
        </button>
      </section>
    </main>
  );
}

function HealthDetails({ health }: { health: HealthState }) {
  if (health.kind === "loading") return <p>Checking services…</p>;
  if (health.kind === "error") {
    return <p>The API could not be reached. Check that the platform is running.</p>;
  }
  const { status, components } = health.report;
  return (
    <>
      <p>{status === "ok" ? "All services are running." : "Some services are unavailable."}</p>
      <ul>
        {Object.entries(components).map(([name, componentStatus]) => (
          <li key={name}>
            {name}: {componentStatus}
          </li>
        ))}
      </ul>
    </>
  );
}
