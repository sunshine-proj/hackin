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
// The parcel API, version 2, with version 1 still served for the old app.
const users = [
  { id: 1, name: "lena", password: "tea-garden-2026", role: "customer", displayName: "Lena", resetCode: "HACKIN{681eaa62d0922df17366833beea83a09}" },
  { id: 2, name: "admin", password: "lantern-admin-2026", role: "admin", displayName: "Admin", resetCode: "000000" },
];
const orders = [
  { id: 1, owner: 1, content: "Green tea x2", state: "sent", note: "" },
  { id: 2, owner: 2, content: "Teapot", state: "packed", note: "Warehouse code HACKIN{595ad35d35bc61ef71ce9dbb49be0a15}" },
];
const report = { orders: orders.length, adminNote: "Board copy HACKIN{1585c8b9cc22bc0795630728295d16e5}" };
const tokens = new Map();
const showUser = ({ id, name, displayName, role }) => ({ id, name, displayName, role });
const showOrder = ({ id, content, state }) => ({ id, content, state });

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  // Version 1: the old app. It was never switched off, and it has no sign-in.
  if (route === "GET /api/v1/orders") return send(response, 200, orders);
  if (route === "GET /api/v1/report") return send(response, 200, report);
  const v1user = /^\/api\/v1\/users\/(\d+)$/.exec(url.pathname);
  if (request.method === "GET" && v1user) {
    const user = users.find((u) => u.id === Number(v1user[1]));
    return user ? send(response, 200, { ...user, password: undefined }) : send(response, 404, { error: "Not found" });
  }
  if (route === "POST /api/v2/login") {
    const body = await readBody(request);
    const user = users.find((u) => u.name === body.name && u.password === body.password);
    if (!user) return send(response, 401, { error: "Wrong name or password" });
    const token = randomUUID();
    tokens.set(token, user);
    return send(response, 200, { token, user: showUser(user) });
  }
  const user = tokens.get(/^Bearer (\S+)$/.exec(request.headers.authorization ?? "")?.[1]);
  if (!user) return send(response, 401, { error: "Sign in first" });
  if (route === "GET /api/v2/orders") return send(response, 200, orders.filter((o) => o.owner === user.id).map(showOrder));
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
