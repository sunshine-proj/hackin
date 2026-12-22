import { createServer } from "node:http";
import { createHmac, randomUUID } from "node:crypto";

const send = (response, status, body) => {
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(body));
};
const readBody = async (request) => {
  const parts = [];
  for await (const part of request) parts.push(part);
  return Buffer.concat(parts).toString();
};
const bearer = (request) => /^Bearer (\S+)$/.exec(request.headers.authorization ?? "")?.[1];
// The parcel API. A payment provider sends signed messages. A message that arrives again is credited again.
import { createHmac as hmac } from "node:crypto";
const PAYMENT_SECRET = "lab-payment-secret";
const sign = (text) => hmac("sha256", PAYMENT_SECRET).update(text).digest("hex");

const balances = new Map([["lena", 0]]);
const seen = new Set();
let lastMessage = null;
let nextId = 1000;

function credit(body) {
  const { id, user, amount } = JSON.parse(body);
  const duplicate = seen.has(id);
  seen.add(id);
  balances.set(user, (balances.get(user) ?? 0) + amount); // No check against the ids that were already credited.
  return duplicate;
}
// The provider's message is sent every ten seconds, and its last copy is shown on its status page.
function publish() {
  const body = JSON.stringify({ id: nextId++, user: "lena", amount: 50 });
  const time = Math.floor(Date.now() / 1000);
  lastMessage = { body, signature: `t=${time},v1=${sign(`${time}.${body}`)}` };
  credit(body);
}
publish();
setInterval(publish, 10000);

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "GET /provider/last") return send(response, 200, lastMessage ?? {});
  if (route === "POST /payments") {
    const body = await readBody(request);
    const header = request.headers["payment-signature"] ?? "";
    const [, time, signature] = /^t=(\d+),v1=([0-9a-f]+)$/.exec(header) ?? [];
    if (!time) return send(response, 401, { error: "No signature" });
    if (Math.abs(Date.now() / 1000 - Number(time)) > 300) return send(response, 401, { error: "Too old" });
    if (signature !== sign(`${time}.${body}`)) return send(response, 401, { error: "Wrong signature" });
    const duplicate = credit(body);
    const answer = { received: JSON.parse(body).id };
    if (duplicate) answer.note = "Accepted again. Tag: HACKIN{197e2b8ad0ec5bbda3b4625eb31e0030}";
    return send(response, 200, answer);
  }
  const user = /^Bearer lena$/.test(request.headers.authorization ?? "");
  if (route === "GET /me") return user ? send(response, 200, { name: "lena", balance: balances.get("lena") }) : send(response, 401, { error: "Sign in first" });
  if (route === "GET /vault") {
    if (!user) return send(response, 401, { error: "Sign in first" });
    const balance = balances.get("lena");
    if (balance < 100) return send(response, 403, { error: "The vault opens at a balance of 100" });
    return send(response, 200, { vault: "Vault key: HACKIN{ce5de1630c744f377fa4bfee6cdd724a}" });
  }
  if (route === "GET /vault/reserve") {
    if (!user) return send(response, 401, { error: "Sign in first" });
    if (balances.get("lena") < 500) return send(response, 403, { error: "The reserve opens at a balance of 500" });
    return send(response, 200, { reserve: "Reserve code: HACKIN{043c634dd19ea5202612a1514b45500e}" });
  }
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
