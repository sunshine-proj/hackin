export type ComponentStatus = "ok" | "unavailable";

export interface HealthReport {
  status: ComponentStatus;
  components: Record<string, ComponentStatus>;
}

export interface User {
  username: string;
  role: "player" | "admin";
}

export interface ChallengeSummary {
  id: string;
  name: string;
  category: string;
  difficulty: "beginner" | "intermediate" | "advanced";
  description: string;
  points: number;
  estimated_minutes: number;
}

export interface Objective {
  id: string;
  type: string;
  title: string;
  description: string;
  points: number;
  required: boolean;
}

export interface Hint {
  id: string;
  objective_id: string | null;
  cost: number;
}

export interface ChallengeDetail extends ChallengeSummary {
  learning_objectives: string[];
  prerequisites: string[];
  objectives_ordered: boolean;
  objectives: Objective[];
  hints: Hint[];
  guide: string;
}

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request(path: string, init: RequestInit = {}): Promise<Response> {
  const response = await fetch(`/api${path}`, init);
  if (!response.ok) {
    throw new ApiError(response.status, await errorMessage(response));
  }
  return response;
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    if (typeof body === "object" && body !== null && "detail" in body) {
      if (typeof body.detail === "string") return body.detail;
    }
  } catch {
    // Not JSON, for example a proxy error page.
  }
  return "Something went wrong. Try again.";
}

/** Fetch platform health. The API sends a full report with 503 when a component is down. */
export async function fetchHealth(): Promise<HealthReport> {
  const response = await fetch("/api/health");
  if (!response.ok && response.status !== 503) {
    throw new ApiError(response.status, "The API could not be reached.");
  }
  return (await response.json()) as HealthReport;
}

/** Return the signed-in user, or null when signed out. */
export async function fetchSession(): Promise<User | null> {
  try {
    return (await (await request("/session")).json()) as User;
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return null;
    throw error;
  }
}

export async function signIn(username: string, password: string): Promise<User> {
  const response = await request("/session", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  return (await response.json()) as User;
}

export async function signOut(): Promise<void> {
  await request("/session", { method: "DELETE" });
}

export async function fetchChallenges(): Promise<ChallengeSummary[]> {
  return (await (await request("/challenges")).json()) as ChallengeSummary[];
}

export async function fetchChallenge(id: string): Promise<ChallengeDetail> {
  const response = await request(`/challenges/${encodeURIComponent(id)}`);
  return (await response.json()) as ChallengeDetail;
}
