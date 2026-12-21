export type ComponentStatus = "ok" | "unavailable";

export interface HealthReport {
  status: ComponentStatus;
  components: Record<string, ComponentStatus>;
}

function isHealthReport(value: unknown): value is HealthReport {
  return (
    typeof value === "object" &&
    value !== null &&
    "status" in value &&
    "components" in value &&
    typeof value.components === "object" &&
    value.components !== null
  );
}

/** Fetch platform health. The API sends a full report with 503 when a component is down. */
export async function fetchHealth(signal?: AbortSignal): Promise<HealthReport> {
  const response = await fetch("/api/health", { signal: signal ?? null });
  if (!response.ok && response.status !== 503) {
    throw new Error(`Health request failed with status ${response.status}`);
  }
  const body: unknown = await response.json();
  if (!isHealthReport(body)) {
    throw new Error("Unexpected health response");
  }
  return body;
}
