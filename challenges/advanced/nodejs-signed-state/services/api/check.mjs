// Start a copy of the player's service and test one objective.
import { fork } from "node:child_process";
import { once } from "node:events";
import { setTimeout as sleep } from "node:timers/promises";
import { createHash } from "node:crypto";

const PORT = "8099";
const server = fork("/home/player/app/server.mjs", [], {
  cwd: "/home/player/app",
  env: { ...process.env, PORT },
  execArgv: ["--import", "/usr/local/bin/clock.mjs"],
  stdio: ["ignore", "ignore", "ignore", "ipc"],
});

async function send(user, method, path, content) {
  const response = await fetch(`http://127.0.0.1:${PORT}${path}`, {
    method,
    headers: { Authorization: `Bearer lab-token-${user}` },
    body: content === undefined ? undefined : JSON.stringify(content),
    signal: AbortSignal.timeout(1500),
  });
  return { status: response.status, body: await response.json().catch(() => null) };
}

const quote = async (user, item, quantity) => (await send(user, "POST", "/quotes", { item, quantity })).body;
const order = (user, state) => send(user, "POST", "/orders", { state });
const refused = (result) => result.status >= 400 && result.status < 500;
const orderCount = async (user) => (await send(user, "GET", "/orders")).body.length;

async function moveClock(minutes) {
  server.send({ offset: minutes * 60_000 });
  await once(server, "message");
}

/** Replace every "total" in a value, at any depth. Returns whether there was one. */
function lowerTotal(value) {
  let found = false;
  if (value && typeof value === "object") {
    for (const key of Object.keys(value)) {
      if (key === "total" && typeof value[key] === "number") {
        value[key] = 1;
        found = true;
      } else if (lowerTotal(value[key])) {
        found = true;
      }
    }
  }
  return found;
}

/** Ways to change the price in a state, with and without new checksums. */
function forgeries(state, other) {
  const parts = state.split(".");
  const results = [parts.slice(0, -1).join("."), `${state}x`, `${parts.slice(0, -1).join(".")}.`];
  parts.forEach((part, index) => {
    let content;
    try {
      content = JSON.parse(Buffer.from(part, "base64url").toString());
    } catch {
      return;
    }
    if (!lowerTotal(content)) return;
    const changed = Buffer.from(JSON.stringify(content)).toString("base64url");
    const rest = parts.map((value, i) => (i === index ? changed : value));
    const without = rest.filter((_, i) => i !== parts.length - 1 || i === index);
    results.push(rest.join("."), without.join("."));
    for (const encoding of ["base64url", "hex", "base64"]) {
      const checksum = createHash("sha256").update(changed).digest(encoding);
      results.push([...without, checksum].join("."));
      results.push([...rest.slice(0, -1), checksum].join("."));
    }
    // The signature of another, real state.
    results.push([...rest.slice(0, -1), other.split(".").at(-1)].join("."));
  });
  return [...new Set(results)].filter((forged) => forged !== state);
}

/** Every text that a state could contain, decoded where it looks encoded. */
function readable(state) {
  const texts = [state];
  for (const piece of state.split(/[^A-Za-z0-9_\-+/=]+/)) {
    const candidates = [Buffer.from(piece, "base64")];
    if (/^([0-9a-f]{2})+$/i.test(piece)) candidates.push(Buffer.from(piece, "hex"));
    for (const bytes of candidates) {
      const text = bytes.toString();
      const printable = text.replace(/[^\x20-\x7e]/g, "").length;
      if (text.length > 0 && printable / text.length > 0.9) texts.push(text);
    }
  }
  return texts;
}

const objectives = {
  signature: async () => {
    const before = await orderCount("ada");
    const real = await quote("ada", "teapot", 1);
    const other = await quote("ada", "green-tea", 1);
    const forged = forgeries(real.state, other.state);
    if (forged.length < 5) return false;
    for (const state of forged) {
      if (!refused(await order("ada", state))) return false;
    }
    if ((await orderCount("ada")) !== before) return false;
    const placed = await order("ada", real.state);
    return placed.status === 200 && placed.body.total === 3900;
  },
  binding: async () => {
    // Ben is a member, and pays less.
    const ben = await quote("ben", "teapot", 1);
    if (ben.total !== 3510 || !refused(await order("ada", ben.state))) return false;
    // A draft holds whatever its writer wants.
    const fake = { id: `x${Date.now()}`, item: "teapot", quantity: 1, total: 1, cost: 0, supplier: "x" };
    const draft = (await send("ada", "POST", "/drafts", fake)).body.state;
    if (!refused(await order("ada", draft))) return false;
    const wrapped = (await send("ada", "POST", "/drafts", { state: draft })).body.state;
    if (!refused(await order("ada", wrapped))) return false;
    const letter = (await send("ada", "POST", "/drafts", { note: "Happy birthday" })).body.state;
    if (!refused(await send("ben", "POST", "/drafts/open", { state: letter }))) return false;
    if (!refused(await send("ada", "POST", "/drafts/open", { state: ben.state }))) return false;
    const own = await quote("ada", "teapot", 1);
    if (!refused(await send("ada", "POST", "/drafts/open", { state: own.state }))) return false;
    if ((await order("ben", ben.state)).body?.total !== 3510) return false;
    return (await order("ada", own.state)).body?.total === 3900;
  },
  expiry: async () => {
    const first = await quote("ada", "teapot", 1);
    const second = await quote("ada", "green-tea", 2);
    const letter = (await send("ada", "POST", "/drafts", { note: "Later" })).body.state;
    await moveClock(14);
    if ((await order("ada", first.state)).status !== 200) return false;
    if ((await send("ada", "POST", "/drafts/open", { state: letter })).body?.note !== "Later") return false;
    await moveClock(16);
    if (!refused(await order("ada", second.state))) return false;
    if (!refused(await send("ada", "POST", "/drafts/open", { state: letter }))) return false;
    // New states made at this time are fine.
    const fresh = await quote("ada", "green-tea", 2);
    return (await order("ada", fresh.state)).status === 200;
  },
  replay: async () => {
    const before = await orderCount("ada");
    const { state } = await quote("ada", "teapot", 1);
    const results = await Promise.all(Array.from({ length: 10 }, () => order("ada", state)));
    if (results.filter((result) => result.status === 200).length !== 1) return false;
    if (!results.every((result) => result.status === 200 || refused(result))) return false;
    // The same state, written in another way.
    const parts = state.split(".");
    const variants = [`${state}=`, `${state}==`, ` ${state}`, `${state}\n`];
    for (let i = 0; i < parts.length; i++) {
      variants.push(parts.map((part, j) => (j === i ? `${part}=` : part)).join("."));
    }
    for (const variant of variants) {
      if (!refused(await order("ada", variant))) return false;
    }
    if ((await orderCount("ada")) !== before + 1) return false;
    // Two quotes for the same thing are two orders.
    const again = await Promise.all([quote("ada", "teapot", 1), quote("ada", "teapot", 1)]);
    const placed = await Promise.all(again.map((result) => order("ada", result.state)));
    return placed.every((result) => result.status === 200) && (await orderCount("ada")) === before + 3;
  },
  contents: async () => {
    const tea = await quote("ada", "green-tea", 3);
    const pot = await quote("ben", "teapot", 2);
    for (const [state, cost] of [[tea.state, 1230], [pot.state, 2240]]) {
      for (const text of readable(state)) {
        if (/Uji Leaf|Clayworks/i.test(text)) return false;
        if (new RegExp(`[:=]\\s*"?${cost}(?![0-9])`).test(text)) return false;
      }
    }
    if ((await order("ada", tea.state)).status !== 200) return false;
    if ((await order("ben", pot.state)).status !== 200) return false;
    const report = (await send("root", "GET", "/report")).body;
    const ada = report.findLast((entry) => entry.user === "ada");
    const ben = report.findLast((entry) => entry.user === "ben");
    return (
      ada?.margin === 3750 - 1230 && ada.supplier === "Uji Leaf Ltd" &&
      ben?.margin === 7020 - 2240 && ben.supplier === "Clayworks Seto"
    );
  },
};

/** Whatever the objective, customers have to be able to shop. */
async function shopWorks() {
  for (let attempt = 0; attempt < 25; attempt++) {
    try {
      await send("ada", "GET", "/items");
      break;
    } catch {
      await sleep(100);
    }
  }
  if ((await send("ada", "GET", "/items")).body?.length !== 2) return false;
  const { total, state } = await quote("ada", "green-tea", 2);
  const placed = await order("ada", state);
  if (total !== 2500 || placed.status !== 200 || placed.body.total !== 2500) return false;
  if ((await quote("ben", "green-tea", 2)).total !== 2250) return false;
  const letter = (await send("ben", "POST", "/drafts", { note: "For you" })).body.state;
  return (await send("ben", "POST", "/drafts/open", { state: letter })).body?.note === "For you";
}

let met = false;
try {
  met = objectives[process.argv[2]] !== undefined && (await shopWorks()) && (await objectives[process.argv[2]]());
} catch {
  // The service stopped or did not answer as expected.
} finally {
  // Wait for its end. Nobody else in the lab would clean up after it.
  const ended = once(server, "exit");
  if (server.exitCode === null && server.kill("SIGKILL")) await ended;
}
process.exit(met ? 0 : 1);
