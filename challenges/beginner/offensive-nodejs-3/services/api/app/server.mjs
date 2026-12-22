import { createServer } from "node:http";
import { randomUUID } from "node:crypto";

const send = (response, status, body) => {
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(body));
};
const readBody = async (request) => {
  const parts = [];
  for await (const part of request) parts.push(part);
  return JSON.parse(Buffer.concat(parts).toString() || "{}");
};
// The parcel API. Its answers are the whole records, so internal fields are sent too.
const users = [
  { id: 1, name: "lena", role: "customer", displayName: "Lena", supportCode: "HACKIN{b3a73fd799580057493b28748d966d83}", internalNote: "" },
  { id: 2, name: "admin", role: "admin", displayName: "Admin", supportCode: "ADMIN-7", internalNote: "" },
];
const orders = [
  { id: 1, owner: 1, content: "Green tea x2", state: "sent", riskScore: 2, riskNote: "" },
  { id: 2, owner: 1, content: "Teapot", state: "packed", riskScore: 7, riskNote: "Check the card: HACKIN{a287bb9fea68911cac68ad273d8c9d9f}" },
];
const notes = { 1: "Customer since 2024. Internal: HACKIN{2e8d8bfb644e6b41ecc1b6fd5e46cc97}" };
const tokens = new Map();
const passwords = new Map([["lena", "tea-garden-2026"], ["admin", "lantern-admin-2026"]]);
const withNote = (user) => ({ ...user, internalNote: notes[user.id] ?? "" });
const orderFor = (order) => ({ ...order });

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "POST /login") {
    const body = await readBody(request);
    const user = users.find((u) => u.name === body.name && passwords.get(u.name) === body.password);
    if (!user) return send(response, 401, { error: "Wrong name or password" });
    const token = randomUUID();
    tokens.set(token, user);
    return send(response, 200, { token, user: { ...user } });
  }
  const user = tokens.get(/^Bearer (\S+)$/.exec(request.headers.authorization ?? "")?.[1]);
  if (!user) return send(response, 401, { error: "Sign in first" });
  if (route === "GET /me") return send(response, 200, withNote(user));
  const order = /^\/orders\/(\d+)$/.exec(url.pathname);
  if (request.method === "GET" && order) {
    const found = orders.find((o) => o.id === Number(order[1]) && o.owner === user.id);
    return found ? send(response, 200, orderFor(found)) : send(response, 404, { error: "Not found" });
  }
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
