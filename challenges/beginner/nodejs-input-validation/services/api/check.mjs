// Start a copy of the player's service and test one objective.
import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";

const PORT = "8099";
const valid = { product: "teapot", quantity: 2, address: "1 Example Street" };
const invalid = {
  quantity: [0, -3, 1.5, 101, "2", null, [2]].map((quantity) => ({ ...valid, quantity })),
  product: ["sofa", "", "constructor", "__proto__", 1, null].map((product) => ({
    ...valid,
    product,
  })),
  address: ["", "   ", "x".repeat(201), 5, null, ["x"]].map((address) => ({ ...valid, address })),
};

const server = spawn("node", ["/home/player/app/server.mjs"], {
  env: { ...process.env, PORT },
  stdio: "ignore",
});

async function send(body) {
  const url = `http://127.0.0.1:${PORT}/orders`;
  const response = await fetch(url, { method: "POST", body, signal: AbortSignal.timeout(1000) });
  return { status: response.status, text: await response.text() };
}

async function waitForServer() {
  for (let attempt = 0; attempt < 25; attempt++) {
    try {
      return await send(JSON.stringify(valid));
    } catch {
      await sleep(100);
    }
  }
  throw new Error("The service does not start");
}

async function isMet(objective) {
  // Whatever the objective, valid orders have to be accepted.
  if ((await waitForServer()).status !== 201) return false;
  for (const order of [{ ...valid, quantity: 100 }, { ...valid, product: "tea towel" }]) {
    if ((await send(JSON.stringify(order))).status !== 201) return false;
  }
  if (objective === "error-details") {
    const { status, text } = await send("this is not JSON");
    return status >= 400 && !/\.mjs|node:|SyntaxError|JSON at/.test(text);
  }
  for (const order of invalid[objective]) {
    if ((await send(JSON.stringify(order))).status !== 400) return false;
  }
  return true;
}

let met = false;
try {
  met = await isMet(process.argv[2]);
} catch {
  // The service stopped or did not answer.
} finally {
  server.kill("SIGKILL");
}
process.exit(met ? 0 : 1);
