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
// The parcel API. Each order and invoice has an owner, but the lookups do not check it.
const users = [
  { id: 1, name: "lena", password: "tea-garden-2026", role: "customer", displayName: "Lena", privateNote: "" },
  { id: 2, name: "marta", password: "marta-office-2026", role: "admin", displayName: "Marta", privateNote: "Board pass: HACKIN{f2ed8e9bb3cecff28fb6ec618983d097}" },
  { id: 3, name: "omar", password: "omar-parcel-2026", role: "customer", displayName: "Omar", privateNote: "" },
];
const orders = [
  { id: 1, owner: 1, content: "Green tea x2", note: "" },
  { id: 2, owner: 1, content: "Teapot", note: "" },
  { id: 3, owner: 3, content: "Desk lamp", note: "Customs code: HACKIN{af218b2bc56a8d0356ac2f328a957cf1}" },
];
const invoices = [
  { id: 1, owner: 1, amount: 24 },
  { id: 4, owner: 3, amount: 80, note: "Paid by card. Audit tag: HACKIN{af1da830416e2d03344260d5a5161af6}" },
];
const tokens = new Map();
const show = ({ id, name, displayName, role }) => ({ id, name, displayName, role });

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "POST /login") {
    const body = JSON.parse(await readBody(request) || "{}");
    const user = users.find((u) => u.name === body.name && u.password === body.password);
    if (!user) return send(response, 401, { error: "Wrong name or password" });
    const token = randomUUID();
    tokens.set(token, user);
    return send(response, 200, { token, user: show(user) });
  }
  const user = tokens.get(bearer(request));
  if (!user) return send(response, 401, { error: "Sign in first" });
  if (route === "GET /orders") return send(response, 200, orders.filter((o) => o.owner === user.id));
  const order = /^\/orders\/(\d+)$/.exec(url.pathname);
  if (request.method === "GET" && order) {
    const found = orders.find((o) => o.id === Number(order[1]));
    return found ? send(response, 200, found) : send(response, 404, { error: "Not found" });
  }
  const person = /^\/users\/(\d+)$/.exec(url.pathname);
  if (request.method === "GET" && person) {
    const found = users.find((u) => u.id === Number(person[1]));
    return found ? send(response, 200, { ...show(found), privateNote: found.privateNote }) : send(response, 404, { error: "Not found" });
  }
  const invoice = /^\/invoices\/(\d+)$/.exec(url.pathname);
  if (request.method === "GET" && invoice) {
    const found = invoices.find((i) => i.id === Number(invoice[1]));
    return found ? send(response, 200, found) : send(response, 404, { error: "Not found" });
  }
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
