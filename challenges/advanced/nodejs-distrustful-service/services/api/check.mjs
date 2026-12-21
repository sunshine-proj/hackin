// Start a copy of the player's service and test one objective.
import { spawn } from "node:child_process";
import { createHmac } from "node:crypto";
import { once } from "node:events";
import { request as open } from "node:http";
import { setTimeout as sleep } from "node:timers/promises";

const PORT = "8099";
const server = spawn("node", ["/home/player/app/server.mjs"], {
  env: { ...process.env, PORT },
  stdio: "ignore",
});

const now = () => Math.floor(Date.now() / 1000);
const encode = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");

function makeToken(content, { alg = "HS256", hash = "sha256", secret = "lab-token-secret" } = {}) {
  const signed = `${encode({ alg, typ: "JWT" })}.${encode(content)}`;
  return `${signed}.${createHmac(hash, secret).update(signed).digest("base64url")}`;
}
const tokenOf = (user) => makeToken({ sub: user, exp: now() + 600 });

async function send(token, method, path, body, headers = {}) {
  const response = await fetch(`http://127.0.0.1:${PORT}${path}`, {
    method,
    headers: { ...(token && { Authorization: `Bearer ${token}` }), ...headers },
    body,
    signal: AbortSignal.timeout(1500),
  });
  return { status: response.status, body: await response.json().catch(() => null) };
}

const as = (user, method, path, content) =>
  send(tokenOf(user), method, path, content && JSON.stringify(content));
const balance = async (user) => (await as(user, "GET", "/me")).body.balance;

/** Report a payment. The parts that are not given are as the provider would send them. */
async function pay(content, { time = now(), secret = "lab-payment-secret", header, sent } = {}) {
  const body = JSON.stringify(content);
  const signature = createHmac("sha256", secret).update(`${time}.${body}`).digest("hex");
  const value = header ?? `t=${time},v1=${signature}`;
  const headers = value === "" ? {} : { "Payment-Signature": value };
  return (await send(null, "POST", "/payments", sent ?? body, headers)).status;
}

/** Send a body in parts without announcing its size, and without ever ending it. */
function sendEndless(bytes) {
  return new Promise((resolve, reject) => {
    const request = open({
      host: "127.0.0.1",
      port: PORT,
      method: "PATCH",
      path: "/settings",
      headers: { Authorization: `Bearer ${tokenOf("ada")}` },
    });
    request.on("response", (response) => {
      resolve(response.statusCode);
      request.destroy();
    });
    request.on("error", reject);
    request.setTimeout(1500, () => request.destroy(new Error("No answer")));
    for (let sent = 0; sent < bytes; sent += 8192) request.write("x".repeat(8192));
  });
}

const objectives = {
  tokens: async () => {
    const valid = { sub: "ada", exp: now() + 600 };
    const [header, content, signature] = tokenOf("ada").split(".");
    const forged = encode({ sub: "root", exp: now() + 600 });
    const refused = [
      `${encode({ alg: "none" })}.${forged}.`,
      `${encode({ alg: "none" })}.${forged}`,
      `${encode({ alg: "hs256" })}.${forged}.${signature}`,
      `${encode({})}.${forged}.${signature}`,
      `${header}.${forged}.${signature}`,
      `${header}.${content}.`,
      `${header}.${content}`,
      `${header}.${content}.${signature.slice(0, -4)}`,
      makeToken(valid, { secret: "another secret" }),
      makeToken(valid, { alg: "HS512", hash: "sha512" }),
      makeToken({ sub: "ada", exp: now() - 5 }),
      makeToken({ sub: "ada" }),
      makeToken({ sub: "ada", exp: "never" }),
      "nonsense",
      "a.b.c",
      "..",
    ];
    for (const token of refused) {
      if ((await send(token, "GET", "/me")).status !== 401) return false;
    }
    return (await as("ben", "GET", "/me")).body.id === "ben";
  },
  payments: async () => {
    // The accent takes two bytes, so the signature fits only the body as it was sent.
    const first = { id: "p-1", user: "ada", amount: 20, note: "café" };
    const time = now();
    if ((await pay(first, { time })) !== 200 || (await balance("ada")) !== 20) return false;
    // The provider repeats itself if it got no answer, so this is not an error.
    if ((await pay(first, { time })) !== 200 || (await pay(first)) !== 200) return false;
    if ((await balance("ada")) !== 20) return false;

    const second = { id: "p-2", user: "ada", amount: 5 };
    const refused = [
      { header: "" },
      { header: "nonsense" },
      { header: `t=${now()},v1=` },
      { header: `t=${now()},v1=abcd` },
      { secret: "another secret" },
      { sent: JSON.stringify({ ...second, amount: 5000 }) },
      { time: now() - 3600 },
      { time: now() + 3600 },
    ];
    for (const change of refused) {
      if ((await pay(second, change)) !== 401) return false;
    }
    // A refused message must not block the real one.
    if ((await pay(second, { time: now() - 120 })) !== 200) return false;
    return (await balance("ada")) === 25;
  },
  vouchers: async () => {
    const attempts = Array.from({ length: 20 }, (_, i) =>
      as(i % 2 ? "ada" : "ben", "POST", "/vouchers/SPRING-10"),
    );
    const statuses = (await Promise.all(attempts)).map((result) => result.status);
    if (statuses.filter((status) => status === 200).length !== 1) return false;
    if (statuses.filter((status) => status === 409).length !== 19) return false;
    if ((await balance("ada")) + (await balance("ben")) !== 10) return false;
    // Other vouchers do not get in each other's way.
    const others = await Promise.all([
      as("root", "POST", "/vouchers/SUMMER-25"),
      as("root", "POST", "/vouchers/AUTUMN-40"),
    ]);
    if (others.some((result) => result.status !== 200)) return false;
    if ((await balance("root")) !== 65) return false;
    return (await as("ada", "POST", "/vouchers/WINTER-99")).status === 404;
  },
  settings: async () => {
    for (const text of [
      '{"__proto__": {"isAdmin": true, "language": "xx"}}',
      '{"constructor": {"prototype": {"isAdmin": true, "language": "xx"}}}',
      '{"mail": {"__proto__": {"isAdmin": true, "language": "xx"}}}',
      '{"mail": {"constructor": {"prototype": {"isAdmin": true, "language": "xx"}}}}',
    ]) {
      const { status } = await send(tokenOf("ada"), "PATCH", "/settings", text);
      if (status !== 200 && status !== 400) return false;
      if ((await as("ben", "GET", "/admin")).status !== 403) return false;
      if ((await as("ben", "GET", "/me")).body.language !== "en") return false;
    }
    // Ordinary changes, also nested and new ones.
    await as("ben", "PATCH", "/settings", { language: "de", mail: { news: false } });
    await as("ben", "PATCH", "/settings", { page: { size: 20 } });
    const { body } = await as("ben", "GET", "/settings");
    return (
      body.language === "de" &&
      body.mail.news === false &&
      body.mail.receipts === true &&
      body.page.size === 20 &&
      (await as("ben", "GET", "/me")).body.language === "de"
    );
  },
  "body-size": async () => {
    const patch = (text) => send(tokenOf("ada"), "PATCH", "/settings", JSON.stringify({ text }));
    if ((await patch("x".repeat(60_000))).status !== 200) return false;
    if ((await patch("x".repeat(70_000))).status !== 413) return false;
    // 40,000 characters, but 80,000 bytes.
    if ((await patch("é".repeat(40_000))).status !== 413) return false;
    if ((await sendEndless(200_000)) !== 413) return false;
    return (await as("ada", "GET", "/me")).status === 200;
  },
};

async function waitForServer() {
  for (let attempt = 0; attempt < 25; attempt++) {
    try {
      return await as("ada", "GET", "/me");
    } catch {
      await sleep(100);
    }
  }
  throw new Error("The service does not start");
}

let met = false;
try {
  // Whatever the objective, users have to be able to work.
  met = (await waitForServer()).status === 200 && (await objectives[process.argv[2]]());
} catch {
  // The service stopped or did not answer as expected.
} finally {
  // Wait for its end. Nobody else in the lab would clean up after it.
  const ended = once(server, "exit");
  if (server.exitCode === null && server.kill("SIGKILL")) await ended;
}
process.exit(met ? 0 : 1);
