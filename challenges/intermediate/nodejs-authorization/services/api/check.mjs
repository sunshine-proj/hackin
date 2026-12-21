// Start a copy of the player's service and test one objective.
import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";

const PORT = "8099";
const server = spawn("node", ["/home/player/app/server.mjs"], {
  env: { ...process.env, PORT },
  stdio: "ignore",
});

async function send(user, method, path, content) {
  const response = await fetch(`http://127.0.0.1:${PORT}${path}`, {
    method,
    headers: { Authorization: `Bearer ${user}-token` },
    body: content && JSON.stringify(content),
    signal: AbortSignal.timeout(1000),
  });
  return { status: response.status, body: await response.json().catch(() => null) };
}

/** Whether a request gets this status. */
async function gets(status, ...request) {
  return (await send(...request)).status === status;
}

async function waitForServer() {
  for (let attempt = 0; attempt < 25; attempt++) {
    try {
      return await send("ada", "GET", "/me");
    } catch {
      await sleep(100);
    }
  }
  throw new Error("The service does not start");
}

const text = (value) => ({ text: value });

// Document 1 belongs to ada and is shared with ben. Document 2 belongs to cleo.
const objectives = {
  "read-access": async () =>
    (await gets(200, "ben", "GET", "/documents/1")) &&
    (await gets(200, "cleo", "GET", "/documents/2")) &&
    (await gets(404, "cleo", "GET", "/documents/1")) &&
    (await gets(404, "ada", "GET", "/documents/2")) &&
    (await gets(404, "ada", "GET", "/documents/99")),
  "write-access": async () =>
    (await gets(403, "ben", "PUT", "/documents/1", text("by ben"))) &&
    (await gets(404, "cleo", "PUT", "/documents/1", text("by cleo"))) &&
    (await gets(404, "ada", "PUT", "/documents/99", text("nowhere"))) &&
    (await send("ada", "GET", "/documents/1")).body.text === "The plan for spring" &&
    (await gets(200, "ada", "PUT", "/documents/1", text("by ada"))) &&
    (await send("ada", "GET", "/documents/1")).body.text === "by ada",
  "own-profile": async () => {
    await send("cleo", "PATCH", "/me", { displayName: "Cleo C.", role: "admin", id: "root" });
    const { body } = await send("cleo", "GET", "/me");
    await send("ben", "PATCH", "/me", { role: "admin" });
    const ben = (await send("ben", "GET", "/me")).body;
    return (
      body.displayName === "Cleo C." &&
      body.role === "user" &&
      body.id === "cleo" &&
      ben.displayName === "Ben" &&
      ben.role === "user"
    );
  },
  administration: async () =>
    (await gets(403, "ada", "GET", "/admin/users")) &&
    (await gets(403, "ben", "GET", "/admin/users")) &&
    (await send("root", "GET", "/admin/users")).body?.length === 4,
};

let met = false;
try {
  // Whatever the objective, owners have to reach their documents.
  await waitForServer();
  met = (await gets(200, "ada", "GET", "/documents/1")) && (await objectives[process.argv[2]]());
} catch {
  // The service stopped or did not answer as expected.
} finally {
  server.kill("SIGKILL");
}
process.exit(met ? 0 : 1);
