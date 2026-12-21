// Start a copy of the player's service and test one objective.
import { spawn } from "node:child_process";
import { once } from "node:events";
import { setTimeout as sleep } from "node:timers/promises";

const PORT = "8099";
const server = spawn("node", ["/home/player/app/server.mjs"], {
  env: { ...process.env, PORT },
  stdio: "ignore",
});

/** Send a request as a user, or as nobody, and return the status and the text. */
async function send(user, method, path, body) {
  const response = await fetch(`http://127.0.0.1:${PORT}${path}`, {
    method,
    headers: user ? { Authorization: `Bearer ${user}-token` } : {},
    body: typeof body === "object" ? JSON.stringify(body) : body,
    signal: AbortSignal.timeout(1000),
  });
  return { status: response.status, text: await response.text() };
}

async function waitForServer() {
  for (let attempt = 0; attempt < 25; attempt++) {
    try {
      return await send("lena", "GET", "/missing");
    } catch {
      await sleep(100);
    }
  }
  throw new Error("The service does not start");
}

const SECRETS = /example-only-7341|db-1\.internal/;

/** Whatever the objective, users have to be able to work. */
async function works() {
  const list = await send("lena", "GET", "/v2/orders");
  const added = await send("omar", "POST", "/v2/orders", { content: "Kettle" });
  const nobody = await send(null, "GET", "/v2/orders");
  return (
    list.status === 200 &&
    JSON.parse(list.text).length === 1 &&
    JSON.parse(added.text).content === "Kettle" &&
    nobody.status === 401 &&
    (await send(null, "GET", "/health")).status === 200
  );
}

const objectives = {
  debug: async () => {
    for (const user of [null, "lena"]) {
      for (const path of ["/debug", "/debug/"]) {
        if ((await send(user, "GET", path)).status !== 404) return false;
      }
    }
    return true;
  },
  "old-version": async () => {
    for (const user of [null, "lena"]) {
      const { status, text } = await send(user, "GET", "/v1/orders");
      if ((status !== 404 && status !== 410) || text.includes("Lamp")) return false;
    }
    return true;
  },
  health: async () => {
    const { text } = await send(null, "GET", "/health");
    const content = JSON.parse(text);
    return content.status === "ok" && Object.keys(content).length === 1 && !SECRETS.test(text);
  },
  errors: async () => {
    // One mistake of a visitor, and one that the service did not expect.
    for (const body of ["this is not JSON", { content: 5 }, {}]) {
      const { status, text } = await send("lena", "POST", "/v2/orders", body);
      if (status < 400 || /\bat |\.mjs|\/home|trim|token|JSON at/i.test(text)) return false;
      if (!JSON.parse(text).error) return false;
    }
    // Messages that are meant for visitors stay.
    return (await send("lena", "POST", "/v2/orders", { content: " " })).text.includes("needs a content");
  },
};

let met = false;
try {
  await waitForServer();
  met = (await works()) && (await objectives[process.argv[2]]());
} catch {
  // The service stopped or did not answer as expected.
} finally {
  // Wait for its end. Nobody else in the lab would clean up after it.
  const ended = once(server, "exit");
  if (server.exitCode === null && server.kill("SIGKILL")) await ended;
}
process.exit(met ? 0 : 1);
