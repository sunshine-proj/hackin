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
// The parcel API. Each weakness is small: the export shows a reset token, the reset does not check who asks, and the
// admin pages trust a signed-in admin. Together they let a customer become the administrator.
const users = [
  { id: 1, name: "lena", password: "tea-garden-2026", role: "customer", notes: "" },
  { id: 2, name: "admin", password: "lantern-admin-2026", role: "admin", notes: "Export note: HACKIN{aa91fe240b2f3fdf972fc7a437e691ea}" },
];
const resetTokens = new Map(users.map((u) => [randomUUID(), u.id]));
const tokenFor = new Map([...resetTokens].map(([token, id]) => [id, token]));
const sessions = new Map();

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "POST /login") {
    const body = JSON.parse(await readBody(request) || "{}");
    const user = users.find((u) => u.name === body.name && u.password === body.password);
    if (!user) return send(response, 401, { error: "Wrong name or password" });
    const token = randomUUID();
    sessions.set(token, user);
    return send(response, 200, { token, name: user.name });
  }
  if (route === "POST /password/reset") {
    const body = JSON.parse(await readBody(request) || "{}");
    const id = resetTokens.get(body.token); // Any valid reset token works for any account.
    const user = users.find((u) => u.id === id);
    if (!user || typeof body.password !== "string") return send(response, 400, { error: "Not possible" });
    user.password = body.password;
    return send(response, 200, { reset: user.name });
  }
  const me = sessions.get(bearer(request));
  if (!me) return send(response, 401, { error: "Sign in first" });
  const export_ = /^\/users\/(\d+)\/export$/.exec(url.pathname);
  if (request.method === "GET" && export_) {
    const user = users.find((u) => u.id === Number(export_[1]));
    if (!user) return send(response, 404, { error: "Not found" });
    // The export is meant for the owner of the account, but any signed-in user gets it.
    return send(response, 200, { id: user.id, name: user.name, role: user.role, notes: user.notes, resetToken: tokenFor.get(user.id) });
  }
  if (route === "GET /admin/report") return me.role === "admin" ? send(response, 200, { report: "Board report. Tag: HACKIN{b62d5e71df98f983e332c9c7c0a05a05}" }) : send(response, 403, { error: "Administrators only" });
  if (route === "GET /admin/audit") return me.role === "admin" ? send(response, 200, { audit: "Audit tag: HACKIN{98c3427f53c9358d275879d47c4a205a}" }) : send(response, 403, { error: "Administrators only" });
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
