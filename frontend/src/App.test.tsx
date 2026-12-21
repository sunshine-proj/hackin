import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";
import type { ChallengeDetail, ChallengeSummary } from "./api";

const user = { username: "ada", role: "player" };

function summary(id: string, changes: Partial<ChallengeSummary> = {}): ChallengeSummary {
  return {
    id,
    name: `Challenge ${id}`,
    category: "web",
    difficulty: "beginner",
    description: "A description.",
    points: 100,
    estimated_minutes: 15,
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
    },
  ],
  hints: [{ id: "h", objective_id: null, cost: 10 }],
  guide:
    'Look **closely**.\n\n<script>alert(1)</script><b id="raw">raw</b>\n\n[bad](javascript:alert(1)) ![pixel](https://tracker.example/x.png)',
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
  replies = { "GET /api/session": () => Response.json(user) };
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    const reply = replies[`${init?.method ?? "GET"} ${url}`];
    if (!reply) throw new TypeError(`Unexpected request: ${url}`);
    return reply();
  });
});

afterEach(() => {
  cleanup();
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
  replies["GET /api/challenges"] = () => Response.json([]);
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
    Response.json([
      summary("one"),
      summary("two", { category: "linux" }),
      summary("three", { difficulty: "advanced" }),
    ]);
  open();
  await screen.findByText("Showing 3 of 3");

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

  replies["GET /api/challenges"] = () => Response.json([summary("one")]);
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByText("Showing 1 of 1")).toBeTruthy();
});

test("a challenge page renders Markdown without unsafe content", async () => {
  replies["GET /api/challenges/one"] = () => Response.json(detail);
  open("/challenges/one");

  expect((await screen.findByText("closely")).tagName).toBe("STRONG");
  expect(screen.getByText("Hint 1: costs 10 points")).toBeTruthy();
  expect(document.querySelector("script, img, #raw")).toBeNull();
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
