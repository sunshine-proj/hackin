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
// The parcel API. Its debugging endpoints were meant for development, and are still on.
const config = { port: 8080, databaseUrl: "postgres://parcel@db/parcels", paymentKey: "HACKIN{c5b6ca4f29a1555b18c31cc287608854}" };
const log = [
  "starting server",
  "connected to the payment provider",
  "sync worker started with token HACKIN{ee90f96f42bd1af12e54bf11de900332}",
];
const users = [
  { id: 1, name: "lena", password: "tea-garden-2026", role: "customer", displayName: "Lena" },
  { id: 2, name: "admin", password: "lantern-admin-2026", role: "admin", displayName: "Admin", note: "Reset note: HACKIN{dd0050b5128f07a274b296e2667a7296}" },
];
const orders = [
  { id: 1, owner: 1, content: "Green tea x2", state: "sent" },
  { id: 2, owner: 2, content: "Teapot", state: "packed" },
];
const tokens = new Map();
const showUser = ({ id, name, displayName, role }) => ({ id, name, displayName, role });
const showOrder = ({ id, content, state }) => ({ id, content, state });

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "GET /debug/config") return send(response, 200, config);
  if (route === "GET /debug/logs") return send(response, 200, { lines: log });
  if (route === "GET /debug/users") return send(response, 200, users.map(({ password, ...rest }) => rest));
  if (route === "POST /login") {
    const body = await readBody(request);
    const user = users.find((u) => u.name === body.name && u.password === body.password);
    if (!user) return send(response, 401, { error: "Wrong name or password" });
    const token = randomUUID();
    tokens.set(token, user);
    return send(response, 200, { token, user: showUser(user) });
  }
  const user = tokens.get(/^Bearer (\S+)$/.exec(request.headers.authorization ?? "")?.[1]);
  if (!user) return send(response, 401, { error: "Sign in first" });
  if (route === "GET /orders") return send(response, 200, orders.filter((o) => o.owner === user.id).map(showOrder));
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
