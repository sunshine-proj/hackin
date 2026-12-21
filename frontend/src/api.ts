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

export interface Catalog {
  /** Why no lab can be started right now, or null if one can. */
  start_blocker: string | null;
  challenges: ChallengeSummary[];
  completed_ids: string[];
}

export type InstanceState = "starting" | "running" | "stopping" | "stopped" | "failed" | "expired";

export interface Instance {
  id: string;
  challenge_id: string;
  challenge_name: string;
  state: InstanceState;
  error: string | null;
  /** "http" labs have a URL while running; "terminal" labs are used in a terminal. */
  access: "http" | "terminal";
  url: string | null;
  expires_at: string | null;
}

export interface Objective {
  id: string;
  type: string;
  title: string;
  description: string;
  points: number;
  required: boolean;
  completed: boolean;
  /** Title of the objective to complete first, or null. */
  blocked_by: string | null;
}

export interface Hint {
  id: string;
  objective_id: string | null;
  /** What revealing the hint costs now. */
  cost: number;
  /** Null until revealed. */
  text: string | null;
}

export interface ChallengeDetail extends ChallengeSummary {
  learning_objectives: string[];
  prerequisites: string[];
  objectives_ordered: boolean;
  objectives: Objective[];
  hints: Hint[];
  guide: string;
  completed: boolean;
}

export interface SubmissionResult {
  correct: boolean;
  points_awarded: number;
  challenge_completed: boolean;
}

export interface ChallengeProgress {
  challenge_id: string;
  name: string;
  score: number;
  points: number;
  objectives_completed: number;
  objectives_total: number;
  completed: boolean;
}

export interface Score {
  total: number;
  completed_challenges: number;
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

export async function fetchCatalog(): Promise<Catalog> {
  return (await (await request("/challenges")).json()) as Catalog;
}

export async function fetchChallenge(id: string): Promise<ChallengeDetail> {
  const response = await request(`/challenges/${encodeURIComponent(id)}`);
  return (await response.json()) as ChallengeDetail;
}

export async function fetchInstances(): Promise<Instance[]> {
  return (await (await request("/instances")).json()) as Instance[];
}

export async function fetchInstance(id: string): Promise<Instance> {
  return (await (await request(`/instances/${id}`)).json()) as Instance;
}

export async function startInstance(challengeId: string): Promise<Instance> {
  const path = `/challenges/${encodeURIComponent(challengeId)}/instances`;
  return (await (await request(path, { method: "POST" })).json()) as Instance;
}

export async function changeInstance(id: string, action: "stop" | "reset"): Promise<Instance> {
  return (await (
    await request(`/instances/${id}/${action}`, { method: "POST" })
  ).json()) as Instance;
}

export async function submitFlag(
  instanceId: string,
  objectiveId: string,
  flag: string,
): Promise<SubmissionResult> {
  const response = await request(
    `/instances/${instanceId}/objectives/${encodeURIComponent(objectiveId)}/submit`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ flag }),
    },
  );
  return (await response.json()) as SubmissionResult;
}

export async function revealHint(challengeId: string, hintId: string): Promise<void> {
  const challenge = encodeURIComponent(challengeId);
  await request(`/challenges/${challenge}/hints/${encodeURIComponent(hintId)}/reveal`, {
    method: "POST",
  });
}

export async function fetchProgress(): Promise<ChallengeProgress[]> {
  return (await (await request("/me/progress")).json()) as ChallengeProgress[];
}

export async function fetchScore(): Promise<Score> {
  return (await (await request("/me/score")).json()) as Score;
}
