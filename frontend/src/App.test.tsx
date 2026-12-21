import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { App } from "./App";

const healthy = { status: "ok", components: { database: "ok", provisioner: "ok" } };
const degraded = {
  status: "unavailable",
  components: { database: "ok", provisioner: "unavailable" },
};

function mockFetch(respond: () => Promise<Response>) {
  vi.stubGlobal("fetch", vi.fn(respond));
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows a loading state while checking", () => {
  mockFetch(() => new Promise(() => {}));
  render(<App />);
  expect(screen.getByText("Checking services…")).toBeTruthy();
});

test("shows the status of each service", async () => {
  mockFetch(async () => Response.json(healthy));
  render(<App />);
  expect(await screen.findByText("All services are running.")).toBeTruthy();
  expect(screen.getByText("database: ok")).toBeTruthy();
});

test("shows which service is down when the API reports 503", async () => {
  mockFetch(async () => Response.json(degraded, { status: 503 }));
  render(<App />);
  expect(await screen.findByText("Some services are unavailable.")).toBeTruthy();
  expect(screen.getByText("provisioner: unavailable")).toBeTruthy();
});

test("shows an error when the API is unreachable, and can retry", async () => {
  mockFetch(async () => new Response("Bad gateway", { status: 502 }));
  render(<App />);
  expect(await screen.findByText(/API could not be reached/)).toBeTruthy();

  mockFetch(async () => Response.json(healthy));
  fireEvent.click(screen.getByRole("button", { name: "Check again" }));
  expect(await screen.findByText("All services are running.")).toBeTruthy();
});
