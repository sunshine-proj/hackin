import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";
import type { ChallengeDetail, ChallengeSummary, Instance, InstanceState } from "./api";

vi.mock("./Terminal", () => ({
  default: ({ instanceId }: { instanceId: string }) => <p>Terminal for {instanceId}</p>,
}));

const user = { username: "ada", role: "player" };

function summary(id: string, changes: Partial<ChallengeSummary> = {}): ChallengeSummary {
  return {
    id,
    name: `Challenge ${id}`,
    category: "web",
    tags: ["http"],
    difficulty: "beginner",
    description: "A description.",
    points: 100,
    estimated_minutes: 15,
    locked_by: null,
    ...changes,
  };
}

function catalog(challenges: ChallengeSummary[], start_blocker: string | null = null) {
  return { start_blocker, challenges, completed_ids: ["two"] };
}

function instance(state: InstanceState, changes: Partial<Instance> = {}): Instance {
  return {
    id: "0123456789abcdef",
    challenge_id: "one",
    challenge_name: "Challenge one",
    state,
    error: null,
    access: "http",
    url: state === "running" ? "http://0123456789abcdef.localhost:8481/" : null,
    expires_at: null,
    ...changes,
  };
}

const detail: ChallengeDetail = {
  ...summary("one"),
  learning_objectives: ["Read a response"],
  prerequisites: [],
  objectives_ordered: true,
  objectives: [
    {
      id: "a",
      type: "flag",
      title: "Find it",
      description: "Look around.",
      points: 100,
      required: true,
      completed: false,
      blocked_by: null,
    },
  ],
  hints: [{ id: "h", objective_id: null, cost: 10, text: null }],
  completed: false,
  published: true,
  guide:
    'Look **closely**.\n\n<script>alert(1)</script><b id="raw">raw</b>\n\n[bad](javascript:alert(1)) ![pixel](https://tracker.example/x.png)\n\n| Command | Purpose |\n| --- | --- |\n| `pwd` | Show the directory |',
};

type Reply = () => Response | Promise<Response>;
let replies: Record<string, Reply>;

/** Render the app at a path. Tests set replies by "METHOD /api/path". */
function open(path = "/") {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}

beforeEach(() => {
  replies = {
    "GET /api/session": () => Response.json(user),
    "GET /api/instances": () => Response.json([]),
  };
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    const reply = replies[`${init?.method ?? "GET"} ${url}`];
    if (!reply) throw new TypeError(`Unexpected request: ${url}`);
    return reply();
  });
});

afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

const signedOut: Reply = () => Response.json({ detail: "Sign in to continue." }, { status: 401 });

function submitCredentials() {
  fireEvent.change(screen.getByLabelText("Username"), { target: { value: "ada" } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: "secret" } });
  fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
}

test("signing in opens the catalog, and signing out leaves it", async () => {
  replies["GET /api/session"] = signedOut;
  replies["POST /api/session"] = () => Response.json(user);
  replies["DELETE /api/session"] = () => new Response(null, { status: 204 });
  replies["GET /api/challenges"] = () => Response.json(catalog([]));
  open();

  await screen.findByRole("heading", { name: "Sign in to Hackin" });
  submitCredentials();
  expect(await screen.findByText("No challenges have been published yet.")).toBeTruthy();

  fireEvent.click(screen.getByRole("button", { name: "Sign out" }));
  expect(await screen.findByRole("heading", { name: "Sign in to Hackin" })).toBeTruthy();
});

test("a refused sign-in shows the reason", async () => {
  replies["GET /api/session"] = signedOut;
  replies["POST /api/session"] = () =>
    Response.json({ detail: "Wrong username or password." }, { status: 401 });
  open();

  await screen.findByRole("heading", { name: "Sign in to Hackin" });
  submitCredentials();
  expect(await screen.findByText("Wrong username or password.")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Sign in" })).toHaveProperty("disabled", false);
});

test("an unreachable API can be retried", async () => {
  replies["GET /api/session"] = () => new Response("Bad gateway", { status: 502 });
  open();
  await screen.findByText("Something went wrong. Try again.");

  replies["GET /api/session"] = signedOut;
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByRole("heading", { name: "Sign in to Hackin" })).toBeTruthy();
});

test("an expired session returns to the sign-in page", async () => {
  replies["GET /api/challenges"] = signedOut;
  open();

  expect(await screen.findByText("Your session has ended. Sign in again.")).toBeTruthy();
});

test("the catalog filters by category and difficulty", async () => {
  replies["GET /api/challenges"] = () =>
    Response.json(
      catalog([
        summary("one"),
        summary("two", { category: "linux" }),
        summary("three", { difficulty: "advanced" }),
      ]),
    );
  open();
  await screen.findByText("Showing 3 of 3");
  expect(screen.getAllByText("· ✓ Completed")).toHaveLength(1);

  fireEvent.change(screen.getByLabelText("Category"), { target: { value: "web" } });
  expect(screen.getByText("Showing 2 of 3")).toBeTruthy();

  fireEvent.change(screen.getByLabelText("Difficulty"), { target: { value: "advanced" } });
  expect(screen.getAllByRole("link", { name: /^Challenge / })).toHaveLength(1);
  expect(screen.getByRole("link", { name: "Challenge three" })).toBeTruthy();

  fireEvent.change(screen.getByLabelText("Difficulty"), { target: { value: "intermediate" } });
  expect(screen.getByText("No challenges match these filters.")).toBeTruthy();
});

test("the catalog reports a failure and can retry", async () => {
  replies["GET /api/challenges"] = () => Response.json({}, { status: 500 });
  open();
  await screen.findByText("Something went wrong. Try again.");

  replies["GET /api/challenges"] = () => Response.json(catalog([summary("one")]));
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByText("Showing 1 of 1")).toBeTruthy();
});

test("a challenge page renders Markdown without unsafe content", async () => {
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  open("/challenges/one");

  expect((await screen.findByText("closely")).tagName).toBe("STRONG");
  expect(screen.getByRole("button", { name: "Reveal hint 1 (costs 10 points)" })).toBeTruthy();
  expect(document.querySelector("script, img, #raw")).toBeNull();
  expect(screen.getByRole("cell", { name: "Show the directory" })).toBeTruthy();
  expect(screen.getByText("bad").getAttribute("href")).toBe("");
});

test("an unknown challenge is reported", async () => {
  replies["GET /api/challenges/nope"] = () =>
    Response.json({ detail: "Challenge not found." }, { status: 404 });
  open("/challenges/nope");

  expect(await screen.findByRole("heading", { name: "Challenge not found" })).toBeTruthy();
});

test("the status page shows which service is down and can check again", async () => {
  const components = { database: "ok", provisioner: "unavailable" };
  replies["GET /api/health"] = () =>
    Response.json({ status: "unavailable", components }, { status: 503 });
  open("/status");
  expect(await screen.findByText("Provisioner: unavailable")).toBeTruthy();

  replies["GET /api/health"] = () =>
    Response.json({ status: "ok", components: { ...components, provisioner: "ok" } });
  fireEvent.click(screen.getByRole("button", { name: "Check again" }));
  await waitFor(() => expect(screen.getByText("All services are running.")).toBeTruthy());
});

test("the catalog says when no lab can be started", async () => {
  replies["GET /api/challenges"] = () =>
    Response.json(catalog([summary("one")], "All lab places are in use. Try again later."));
  open();

  expect(await screen.findByText("All lab places are in use. Try again later.")).toBeTruthy();
});

test("a lab can be started, opened, reset, and stopped", async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true });
  const path = "/api/instances/0123456789abcdef";
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  replies["POST /api/challenges/one/instances"] = () => Response.json(instance("starting"));
  replies[`GET ${path}`] = () => Response.json(instance("running"));
  replies[`POST ${path}/reset`] = () => Response.json(instance("starting"));
  replies[`POST ${path}/stop`] = () => Response.json(instance("stopping"));
  open("/challenges/one");

  fireEvent.click(await screen.findByRole("button", { name: "Start" }));
  expect(await screen.findByText(/^Starting/)).toBeTruthy();
  expect(screen.getByRole("button", { name: "Reset" })).toHaveProperty("disabled", true);
  expect(screen.queryByRole("link", { name: "Open the lab" })).toBeNull();

  await vi.advanceTimersByTimeAsync(1500);
  const link = await screen.findByRole("link", { name: "Open the lab" });
  expect(link.getAttribute("href")).toBe("http://0123456789abcdef.localhost:8481/");
  expect(link.getAttribute("rel")).toBe("noopener noreferrer");

  fireEvent.click(screen.getByRole("button", { name: "Reset" }));
  expect(await screen.findByText(/^Starting/)).toBeTruthy();
  await vi.advanceTimersByTimeAsync(1500);
  await screen.findByRole("link", { name: "Open the lab" });

  replies[`GET ${path}`] = () => Response.json(instance("stopped"));
  fireEvent.click(screen.getByRole("button", { name: "Stop" }));
  expect(await screen.findByText("Stopping…")).toBeTruthy();
  await vi.advanceTimersByTimeAsync(1500);
  expect(await screen.findByText("Stopped")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Start" })).toBeTruthy();
});

test("a failed lab shows why and can be started again", async () => {
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  replies["POST /api/challenges/one/instances"] = () =>
    Response.json(instance("failed", { error: "The lab took too long to start." }));
  open("/challenges/one");

  fireEvent.click(await screen.findByRole("button", { name: "Start" }));
  expect(await screen.findByText("Failed: The lab took too long to start.")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Start" })).toHaveProperty("disabled", false);
});

test("a refused start shows the reason", async () => {
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  replies["POST /api/challenges/one/instances"] = () =>
    Response.json({ detail: "All lab places are in use. Try again later." }, { status: 409 });
  open("/challenges/one");

  fireEvent.click(await screen.findByRole("button", { name: "Start" }));
  expect(await screen.findByText("All lab places are in use. Try again later.")).toBeTruthy();
});

test("an active lab for another challenge does not get in the way", async () => {
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  replies["GET /api/instances"] = () =>
    Response.json([
      instance("running", { id: "f".repeat(16), challenge_id: "two" }),
      instance("running"),
    ]);
  open("/challenges/one");

  const link = await screen.findByRole("link", { name: "Open the lab" });
  expect(link.getAttribute("href")).toContain("0123456789abcdef");
});

const achievements = {
  title: "Explorer",
  next_title: "Investigator",
  points_to_next: 130,
  current_streak: 2,
  longest_streak: 4,
  badges: [
    { id: "a", name: "First find", description: "Complete an objective.", earned: true },
    { id: "b", name: "On a roll", description: "Three days in a row.", earned: false },
  ],
};

const SUBMIT = "POST /api/instances/0123456789abcdef/objectives/a/submit";

/** Open the challenge with a running lab, and submit a flag. */
async function submitFlag() {
  replies["GET /api/challenges/one"] ??= () => Response.json(detail);
  replies["GET /api/instances"] = () => Response.json([instance("running")]);
  open("/challenges/one");
  const input = await screen.findByLabelText("Flag for “Find it”");
  fireEvent.change(input, { target: { value: "HACKIN{x}" } });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
}

test("a correct flag shows the points and completes the challenge", async () => {
  const [objective] = detail.objectives;
  let solved = false;
  replies["GET /api/challenges/one"] = () =>
    Response.json({
      ...detail,
      completed: solved,
      objectives: [{ ...objective, completed: solved }],
    });
  replies[SUBMIT] = () => {
    solved = true;
    return Response.json({ correct: true, points_awarded: 100, challenge_completed: true });
  };
  await submitFlag();

  expect(await screen.findByText("Challenge complete. Well done!")).toBeTruthy();
  expect(screen.getByText("Correct! You earned 100 points.")).toBeTruthy();
  expect(screen.getByText("✓ Completed")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Submit" })).toBeNull();
  expect(screen.getByRole("button", { name: "Stop" })).toBeTruthy();
});

test("a wrong flag can be corrected", async () => {
  replies[SUBMIT] = () =>
    Response.json({ correct: false, points_awarded: 0, challenge_completed: false });
  await submitFlag();

  expect(await screen.findByText("That is not the right flag. Try again.")).toBeTruthy();
  expect(screen.getByLabelText("Flag for “Find it”")).toHaveProperty("value", "HACKIN{x}");
  await waitFor(() =>
    expect(screen.getByRole("button", { name: "Submit" })).toHaveProperty("disabled", false),
  );
});

test("a refused submission shows the reason", async () => {
  replies[SUBMIT] = () => Response.json({ detail: "Too many attempts." }, { status: 429 });
  await submitFlag();

  expect(await screen.findByText("Too many attempts.")).toBeTruthy();
});

test("flags cannot be entered without a running lab or before earlier objectives", async () => {
  const [objective] = detail.objectives;
  replies["GET /api/challenges/one"] = () =>
    Response.json({
      ...detail,
      objectives: [objective, { ...objective, id: "b", title: "Next", blocked_by: "Find it" }],
    });
  open("/challenges/one");
  expect(await screen.findByText("Start the lab to complete objectives.")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Submit" })).toBeNull();
  cleanup();

  replies["GET /api/instances"] = () => Response.json([instance("running")]);
  open("/challenges/one");
  expect(await screen.findByLabelText("Flag for “Find it”")).toBeTruthy();
  expect(screen.queryByLabelText("Flag for “Next”")).toBeNull();
  expect(screen.getByText("Complete “Find it” first.")).toBeTruthy();
});

test("a hint is shown after it is revealed", async () => {
  let text: string | null = null;
  replies["GET /api/challenges/one"] = () =>
    Response.json({ ...detail, hints: [{ id: "h", objective_id: "a", cost: 10, text }] });
  replies["POST /api/challenges/one/hints/h/reveal"] = () => {
    text = "Look closer.";
    return new Response(null, { status: 204 });
  };
  open("/challenges/one");

  fireEvent.click(await screen.findByRole("button", { name: "Reveal hint 1 (costs 10 points)" }));
  expect(await screen.findByText("Look closer.")).toBeTruthy();
  expect(screen.queryByRole("button", { name: /Reveal/ })).toBeNull();
});

test("the progress page shows points, completed challenges, and the active lab", async () => {
  replies["GET /api/me/achievements"] = () => Response.json(achievements);
  replies["GET /api/me/score"] = () => Response.json({ total: 70, completed_challenges: 1 });
  replies["GET /api/me/progress"] = () =>
    Response.json([
      {
        challenge_id: "one",
        name: "Challenge one",
        score: 70,
        points: 100,
        objectives_completed: 1,
        objectives_total: 1,
        completed: true,
      },
    ]);
  replies["GET /api/instances"] = () =>
    Response.json([instance("running", { challenge_id: "two", challenge_name: "Challenge two" })]);
  open("/progress");

  expect(await screen.findByText("70")).toBeTruthy();
  expect(screen.getByText("70 of 100")).toBeTruthy();
  expect(screen.getByText("130 more points to become Investigator.")).toBeTruthy();
  expect(screen.getAllByText(/✓ Earned/)).toHaveLength(1);
  expect(screen.getAllByText(/Not earned yet/)).toHaveLength(1);
  expect(screen.getByText("Completed")).toBeTruthy();
  expect(screen.getByRole("link", { name: "Challenge two" })).toBeTruthy();
});

test("the progress page invites new players to begin", async () => {
  replies["GET /api/me/achievements"] = () => Response.json(achievements);
  replies["GET /api/me/score"] = () => Response.json({ total: 0, completed_challenges: 0 });
  replies["GET /api/me/progress"] = () => Response.json([]);
  open("/progress");

  expect(await screen.findByRole("link", { name: "Choose a challenge" })).toBeTruthy();
});

test("a terminal lab shows its terminal while it runs", async () => {
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  replies["GET /api/instances"] = () =>
    Response.json([instance("running", { access: "terminal", url: null })]);
  replies["POST /api/instances/0123456789abcdef/stop"] = () =>
    Response.json(instance("stopping", { access: "terminal" }));
  open("/challenges/one");

  expect(await screen.findByText("Terminal for 0123456789abcdef")).toBeTruthy();
  expect(screen.queryByRole("link", { name: "Open the lab" })).toBeNull();

  fireEvent.click(screen.getByRole("button", { name: "Stop" }));
  await screen.findByText("Stopping…");
  expect(screen.queryByText("Terminal for 0123456789abcdef")).toBeNull();
});

test("the catalog can be searched by words and by tag", async () => {
  replies["GET /api/challenges"] = () =>
    Response.json(
      catalog([
        summary("one", { tags: ["sql", "php"] }),
        summary("two", { description: "About tokens." }),
      ]),
    );
  open();
  await screen.findByText("Showing 2 of 2");

  fireEvent.change(screen.getByLabelText("Search"), { target: { value: "TOKENS two" } });
  expect(screen.getByRole("link", { name: "Challenge two" })).toBeTruthy();
  expect(screen.queryByRole("link", { name: "Challenge one" })).toBeNull();

  fireEvent.change(screen.getByLabelText("Search"), { target: { value: "" } });
  fireEvent.click(screen.getByRole("button", { name: "php" }));
  expect(screen.getByText("Showing 1 of 2")).toBeTruthy();
});

test("learning paths show progress", async () => {
  const step = { difficulty: "beginner", points: 10 };
  replies["GET /api/paths"] = () =>
    Response.json([
      {
        id: "p",
        name: "First steps",
        description: "Begin here.",
        locked: false,
        challenges: [
          { ...step, id: "one", name: "Challenge one", completed: true, locked_by: null },
          { ...step, id: "two", name: "Challenge two", completed: false, locked_by: null },
        ],
      },
    ]);
  open("/paths");

  expect(await screen.findByRole("heading", { name: "First steps" })).toBeTruthy();
  expect(screen.getByText("1 of 2 completed")).toBeTruthy();
  const link = screen.getByRole("link", { name: "Challenge two" });
  expect(link.getAttribute("href")).toBe("/challenges/two");
});

test("a game path marks the levels that are still locked", async () => {
  const step = { difficulty: "beginner", points: 10, completed: false };
  replies["GET /api/paths"] = () =>
    Response.json([
      {
        id: "g",
        name: "The game",
        description: "Thirty levels.",
        locked: true,
        challenges: [
          { ...step, id: "one", name: "Level one", locked_by: null },
          { ...step, id: "two", name: "Level two", locked_by: "Level one" },
        ],
      },
    ]);
  open("/paths");

  expect(await screen.findByText(/Levels open one at a time/)).toBeTruthy();
  expect(screen.getAllByText(/Locked/)).toHaveLength(1);
});

test("a locked level offers no lab, objectives, hints, or guide", async () => {
  replies["GET /api/challenges/one"] = () =>
    Response.json({ ...detail, locked_by: "Level zero", objectives: [], hints: [], guide: "" });
  open("/challenges/one");

  expect(await screen.findByText("Level zero")).toBeTruthy();
  expect(screen.queryByRole("button", { name: /Start/ })).toBeNull();
  expect(screen.queryByRole("heading", { name: "Guide" })).toBeNull();
  expect(screen.queryByRole("heading", { name: "Hints" })).toBeNull();
});

test("the catalog says which level to complete first", async () => {
  replies["GET /api/challenges"] = () =>
    Response.json(catalog([summary("one"), summary("three", { locked_by: "Challenge one" })]));
  open("/");

  expect(await screen.findByText(/Complete Challenge one first/)).toBeTruthy();
});

test("the leaderboard marks the player", async () => {
  const entry = { title: "Explorer", total: 60, completed_challenges: 1 };
  replies["GET /api/leaderboard"] = () =>
    Response.json([
      { ...entry, place: 1, username: "grace", is_you: false },
      { ...entry, place: 1, username: "ada", is_you: true },
    ]);
  open("/leaderboard");

  expect(await screen.findByText("ada (you)")).toBeTruthy();
});

test("an objective without a flag is checked in the lab", async () => {
  const [objective] = detail.objectives;
  let done = false;
  replies["GET /api/instances"] = () => Response.json([instance("running")]);
  replies["GET /api/challenges/one"] = () =>
    Response.json({ ...detail, objectives: [{ ...objective, type: "check", completed: done }] });
  replies["POST /api/instances/0123456789abcdef/objectives/a/check"] = () =>
    Response.json({ correct: done, points_awarded: done ? 100 : 0, challenge_completed: done });
  open("/challenges/one");

  const button = await screen.findByRole("button", { name: "Check my work for “Find it”" });
  fireEvent.click(button);
  expect(await screen.findByText("Not done yet. Keep working on it.")).toBeTruthy();

  done = true;
  await waitFor(() => expect(button).toHaveProperty("disabled", false));
  fireEvent.click(button);
  expect(await screen.findByText("Correct! You earned 100 points.")).toBeTruthy();
});

test("players have no access to administration", async () => {
  open("/admin");

  expect(await screen.findByText("Only administrators can open this page")).toBeTruthy();
  expect(screen.queryByRole("link", { name: "Admin" })).toBeNull();
});

test("administrators can manage labs, challenges, and accounts", async () => {
  const requests: string[] = [];
  let published = true;
  const record = (name: string, reply: Reply) => {
    replies[name] = () => {
      requests.push(name);
      return reply();
    };
  };
  const created_at = "2026-01-01T10:00:00Z";
  replies["GET /api/session"] = () => Response.json({ username: "root", role: "admin" });
  replies["GET /api/admin/users"] = () =>
    Response.json([
      { username: "ada", role: "player", created_at },
      { username: "root", role: "admin", created_at },
    ]);
  replies["GET /api/admin/challenges"] = () =>
    Response.json({
      challenges: [
        {
          id: "one",
          name: "Challenge one",
          content_version: 1,
          published,
          published_in_manifest: true,
          available: true,
        },
      ],
      problems: [{ path: "beginner/broken", message: "README.md: file is missing" }],
    });
  replies["GET /api/admin/instances"] = () =>
    Response.json([{ ...instance("running"), username: "ada", active: true, created_at }]);
  replies["GET /api/admin/instances/0123456789abcdef/logs"] = () =>
    Response.json({ web: "lab output" });
  replies["GET /api/admin/audit"] = () => Response.json([]);
  record("PATCH /api/admin/challenges/one", () => {
    published = false;
    return Response.json({});
  });
  record("POST /api/instances/0123456789abcdef/stop", () => Response.json(instance("stopping")));
  record("POST /api/admin/users", () =>
    Response.json({ detail: "User ada already exists." }, { status: 422 }),
  );
  open("/admin");

  expect(await screen.findByText("README.md: file is missing")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Hide Challenge one" }));
  expect(await screen.findByRole("button", { name: "Publish Challenge one" })).toBeTruthy();

  fireEvent.click(await screen.findByRole("button", { name: "Show output of the lab of ada" }));
  expect(await screen.findByText("lab output")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Stop the lab of ada" }));

  expect(await screen.findByLabelText("Role of root")).toHaveProperty("disabled", true);
  expect(screen.getByLabelText("Role of ada")).toHaveProperty("disabled", false);
  fireEvent.submit(screen.getByRole("form", { name: "Add an account" }));
  expect(await screen.findByText("User ada already exists.")).toBeTruthy();
  expect(requests).toEqual([
    "PATCH /api/admin/challenges/one",
    "POST /api/instances/0123456789abcdef/stop",
    "POST /api/admin/users",
  ]);
});
