import { createServer } from "node:http";
import { randomUUID } from "node:crypto";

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
// The parcel API's purchases. The balance is read, then the purchase waits, then the balance is written.
const balances = new Map([["lena", 100]]);
const start = 100;
let ledger = [];
let ledgerTotal = 0;
let overdrawn = false;
const sessions = new Map();

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "POST /login") {
    const body = JSON.parse(await readBody(request) || "{}");
    if (body.name !== "lena" || body.password !== "tea-garden-2026") return send(response, 401, { error: "Wrong name or password" });
    const token = randomUUID();
    sessions.set(token, "lena");
    return send(response, 200, { token });
  }
  const who = sessions.get(bearer(request));
  if (!who) return send(response, 401, { error: "Sign in first" });
  if (route === "POST /purchase") {
    const body = JSON.parse(await readBody(request) || "{}");
    const price = 60;
    const balance = balances.get(who);            // read the balance
    if (balance < price) return send(response, 402, { error: "Not enough balance" });
    await new Promise((resolve) => setTimeout(resolve, 300)); // the payment provider is slow
    balances.set(who, balances.get(who) - price); // write a balance that was read before the wait
    ledgerTotal += price;
    ledger.push({ item: body.item ?? "Tea", amount: price });
    const answer = { ordered: body.item ?? "Tea", balance: balances.get(who) };
    if (balances.get(who) < 0) { overdrawn = true; answer.overdraft = "Overdraft code: HACKIN{1e4c16420421f30083b7dd8d48c32c30}"; }
    return send(response, 200, answer);
  }
  if (route === "POST /refill") {
    // The demo account is topped up to its starting balance, and its counters are cleared.
    balances.set(who, start);
    ledgerTotal = 0;
    ledger = [];
    overdrawn = false;
    return send(response, 200, { balance: start });
  }
  if (route === "GET /giftcard") {
    if (ledgerTotal <= 300) return send(response, 403, { error: "Gift cards open after 300 of purchases" });
    return send(response, 200, { giftcard: "Gift card code: HACKIN{a780528864e10a5e98329eb658a16d8a}" });
  }
  if (route === "GET /ledger") {
    const answer = { entries: ledger };
    if (overdrawn) answer.auditNote = "Audit tag: HACKIN{c4dcccf956c7d90a55ac5623c08e3eec}";
    return send(response, 200, answer);
  }
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
