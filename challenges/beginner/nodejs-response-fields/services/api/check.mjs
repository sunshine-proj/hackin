// Start a copy of the player's service and test one objective.
import { spawn } from "node:child_process";
import { once } from "node:events";
import { appendFileSync, copyFileSync, cpSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";

const PORT = "8099";
// The records get new fields first, because a list of forbidden fields would not know them.
const copy = mkdtempSync("/tmp/check-");
cpSync("/home/player/app", copy, { recursive: true });
copyFileSync("/opt/home/app/data.mjs", `${copy}/data.mjs`);
appendFileSync(`${copy}/data.mjs`, readFileSync("/usr/local/bin/new-fields.mjs"));
const server = spawn("node", [`${copy}/server.mjs`], {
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

const get = async (user, path) => JSON.parse((await send(user, "GET", path)).text);
/** Whether an object has exactly these fields. */
const hasOnly = (object, ...fields) =>
  Object.keys(object).sort().join() === fields.sort().join();

/** Whatever the objective, the website has to get the fields that it shows. */
async function works() {
  const profile = await get("lena", "/me");
  const people = await get("lena", "/users");
  const parcels = await get("lena", "/parcels");
  return (
    profile.id === 1 &&
    profile.name === "lena" &&
    profile.displayName === "Lena" &&
    profile.email === "lena@mail.example" &&
    people.map((person) => `${person.id}${person.displayName}`).join() === "1Lena,2Omar" &&
    parcels.length === 1 &&
    parcels[0].id === 1001 &&
    parcels[0].content === "Teapot" &&
    parcels[0].state === "on its way" &&
    (await send(null, "GET", "/me")).status === 401
  );
}

const PROFILE = ["id", "name", "displayName", "email"];
const objectives = {
  profile: async () => {
    const changed = await send("lena", "PATCH", "/me", { displayName: "Lena E." });
    return (
      hasOnly(await get("omar", "/me"), ...PROFILE) &&
      hasOnly(JSON.parse(changed.text), ...PROFILE) &&
      JSON.parse(changed.text).displayName === "Lena E." &&
      (await get("lena", "/me")).displayName === "Lena E."
    );
  },
  people: async () =>
    (await get("lena", "/users")).every((person) => hasOnly(person, "id", "displayName")),
  parcels: async () =>
    (await get("omar", "/parcels")).every((parcel) => hasOnly(parcel, "id", "content", "state")),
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
  rmSync(copy, { recursive: true });
}
process.exit(met ? 0 : 1);
