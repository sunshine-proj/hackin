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
// The parcel API. Tokens are signed with HMAC; the token check also accepts the "none" algorithm.
import { createHmac as hmac } from "node:crypto";
const SECRET = randomUUID();
const b64 = (text) => Buffer.from(text).toString("base64url");
const unb64 = (text) => Buffer.from(text, "base64url").toString();
const sign = (text) => hmac("sha256", SECRET).update(text).digest("base64url");

const users = [
  { id: 1, name: "lena", password: "tea-garden-2026", role: "customer" },
  { id: 2, name: "admin", password: "lantern-admin-2026", role: "admin" },
];
const orders = [{ id: 1, owner: 1, content: "Green tea x2" }, { id: 2, owner: 2, content: "Teapot" }];
const adminOrders = [
  { id: 900, owner: 2, content: "Board order", note: "Warehouse key: HACKIN{36ed8d94ffcc6f1a7b64527c181f87b4}" },
];
const report = { parcels: 1400, reviewNote: "Quarter review tag: HACKIN{5e9722ea89fd637878643d29880301e3}" };
const adminUser = { id: 2, name: "admin", secret: "Admin recovery code: HACKIN{699b3e0f0652b3169692438de17ae4f5}" };

function issue(user) {
  const header = b64(JSON.stringify({ alg: "HS256", typ: "JWT" }));
  const payload = b64(JSON.stringify({ sub: user.name, role: user.role }));
  return `${header}.${payload}.${sign(header + "." + payload)}`;
}
// Checks the signature, but a token that says "none" is taken as it is.
function readToken(token) {
  const [header, payload, signature] = token.split(".");
  if (!header || !payload) return null;
  const head = JSON.parse(unb64(header));
  if (head.alg === "none") return JSON.parse(unb64(payload));
  if (signature !== sign(header + "." + payload)) return null;
  return JSON.parse(unb64(payload));
}

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "POST /login") {
    const body = JSON.parse(await readBody(request) || "{}");
    const user = users.find((u) => u.name === body.name && u.password === body.password);
    if (!user) return send(response, 401, { error: "Wrong name or password" });
    return send(response, 200, { token: issue(user) });
  }
  const claims = readToken(bearer(request) ?? "");
  if (!claims) return send(response, 401, { error: "Sign in first" });
  if (route === "GET /orders") return send(response, 200, orders.filter((o) => o.owner === (claims.sub === "lena" ? 1 : 2)));
  if (url.pathname.startsWith("/admin/")) {
    if (claims.role !== "admin") return send(response, 403, { error: "Administrators only" });
    if (route === "GET /admin/orders") return send(response, 200, adminOrders);
    if (route === "GET /admin/report") return send(response, 200, report);
    if (route === "GET /admin/account") return send(response, 200, adminUser);
  }
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
