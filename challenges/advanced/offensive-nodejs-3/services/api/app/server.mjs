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
// The parcel API's basket. The basket travels in a cookie. The cookie's signature covers the items only.
import { createHmac } from "node:crypto";
const KEY = randomUUID();
const sign = (text) => createHmac("sha256", KEY).update(text).digest("base64url");
const CATALOG = { tea: 12, teapot: 40 };
const sessions = new Map();
const b64 = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
const unb64 = (text) => JSON.parse(Buffer.from(text, "base64url").toString());

// The cookie holds the state. Its signature covers the items, but not the total, the coupon, or the vip flag.
function issue(state) {
  const items = b64(state.items);
  const rest = b64({ total: state.total, coupon: state.coupon, vip: state.vip });
  return `${items}.${sign(items)}.${rest}`;
}
function read(cookie) {
  const [items, signature, rest] = (cookie ?? "").split(".");
  if (!items || sign(items) !== signature) return null;
  return { items: unb64(items), ...unb64(rest) };
}
const cookieOf = (request) => /(?:^|; )basket=([^;]+)/.exec(request.headers.cookie ?? "")?.[1];

createServer(async (request, response) => {
  const url = new URL(request.url, "http://127.0.0.1");
  const route = `${request.method} ${url.pathname}`;
  if (route === "GET /health") return send(response, 200, { status: "ok" });
  if (route === "POST /login") {
    const body = JSON.parse(await readBody(request) || "{}");
    if (body.name !== "lena" || body.password !== "tea-garden-2026") return send(response, 401, { error: "Wrong name or password" });
    return send(response, 200, { token: "lena" });
  }
  if (bearer(request) !== "lena") return send(response, 401, { error: "Sign in first" });
  const basket = read(cookieOf(request)) ?? { items: [], total: 0, coupon: "", vip: false };
  if (route === "POST /basket/add") {
    const body = JSON.parse(await readBody(request) || "{}");
    if (!CATALOG[body.sku]) return send(response, 400, { error: "Unknown item" });
    basket.items.push({ sku: body.sku, price: CATALOG[body.sku] });
    basket.total = basket.items.reduce((sum, item) => sum + item.price, 0);
    response.setHeader("Set-Cookie", `basket=${issue(basket)}; Path=/`);
    return send(response, 200, { items: basket.items.length, total: basket.total });
  }
  if (route === "POST /checkout") {
    const body = JSON.parse(await readBody(request) || "{}");
    const charged = basket.total;
    const real = basket.items.reduce((sum, item) => sum + item.price, 0);
    const answer = { charged };
    if (charged !== real) answer.receipt = "Price check failed. Reference: HACKIN{e5f3a485d96cca4fcf0c5d3eba878c30}";
    if (basket.coupon === "STAFF") answer.staff = "Staff coupon. Code: HACKIN{4fc3996fcad4d1cad2822bfb927b95c5}";
    return send(response, 200, answer);
  }
  if (route === "GET /vault") {
    if (!basket.vip) return send(response, 403, { error: "The vault is for vip baskets" });
    return send(response, 200, { vault: "Vault key: HACKIN{51b96bee2c39ef5e738e7f7f6ef22d4b}" });
  }
  send(response, 404, { error: "Not found" });
}).listen(8080, "127.0.0.1");
