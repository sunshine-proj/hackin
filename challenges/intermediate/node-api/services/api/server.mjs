// The delivery service's API. Vulnerable on purpose: do not reuse any of this code.
import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";
import { createServer } from "node:http";

const KEY = randomBytes(32);
const MAX_BODY_BYTES = 10_000;

const users = new Map([
  [1, { id: 1, name: "admin", displayName: "Administrator", role: "admin" }],
  [7, { id: 7, name: "support", displayName: "Support team", role: "staff" }],
  [23, { id: 23, name: "noor", displayName: "Noor", role: "customer" }],
  [42, { id: 42, name: "player", displayName: "Player", role: "customer" }],
]);
const passwords = new Map([["player", "parcel-party"]]);

const orders = new Map([
  [1001, { id: 1001, owner: 23, item: "Safe", note: "Code: HACKIN{4381ff70241b6657a3b4331af8d69db3}", handledBy: 7 }],
  [1002, { id: 1002, owner: 23, item: "Garden gnome", note: "", handledBy: 7 }],
  [1003, { id: 1003, owner: 42, item: "Umbrella", note: "Leave at the door", handledBy: 7 }],
]);
const inboxes = new Map([
  [7, ["The master key is under the mat: HACKIN{afa0be697aa2f12f398ad8a20d262c3c}"]],
  [42, ["Your umbrella is on its way."]],
]);

class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const encode = (value) => Buffer.from(JSON.stringify(value)).toString("base64url");
const decode = (text) => JSON.parse(Buffer.from(text, "base64url").toString());
const sign = (text) => createHmac("sha256", KEY).update(text).digest();

function createToken(user) {
  const content = `${encode({ alg: "HS256", typ: "JWT" })}.${encode({ sub: user.id })}`;
  return `${content}.${sign(content).toString("base64url")}`;
}

function authenticate(request) {
  const token = (request.headers.authorization ?? "").replace(/^Bearer /, "");
  try {
    const [header, payload, signature] = token.split(".");
    // Flaw: the token itself decides whether its signature is checked.
    if (decode(header).alg !== "none") {
      const expected = sign(`${header}.${payload}`);
      const actual = Buffer.from(signature, "base64url");
      if (actual.length !== expected.length || !timingSafeEqual(actual, expected)) throw 0;
    }
    const user = users.get(decode(payload).sub);
    if (user) return user;
  } catch {
    // Anything that cannot be read is not a valid token.
  }
  throw new HttpError(401, "Missing or invalid token");
}

async function readJson(request) {
  let body = "";
  for await (const chunk of request) {
    body += chunk;
    if (body.length > MAX_BODY_BYTES) throw new HttpError(413, "Body too large");
  }
  try {
    const value = JSON.parse(body);
    if (typeof value === "object" && value !== null) return value;
  } catch {
    // Reported below.
  }
  throw new HttpError(400, "The body must be a JSON object");
}

async function handle(request) {
  const route = `${request.method} ${new URL(request.url, "http://localhost").pathname}`;
  if (route === "GET /") return { message: "Delivery API. Sign in at POST /api/login." };
  if (route === "POST /api/login") {
    const { name, password } = await readJson(request);
    if (typeof password !== "string" || passwords.get(name) !== password) {
      throw new HttpError(401, "Wrong name or password");
    }
    return { token: createToken([...users.values()].find((user) => user.name === name)) };
  }

  const user = authenticate(request);
  if (route === "GET /api/me") return user;
  if (route === "PATCH /api/me") {
    // Flaw: every property is accepted, not only displayName.
    return Object.assign(user, await readJson(request));
  }
  if (route === "GET /api/orders") {
    return [...orders.values()].filter((order) => order.owner === user.id);
  }
  const match = /^GET \/api\/orders\/(\d+)$/.exec(route);
  if (match) {
    const order = orders.get(Number(match[1]));
    if (!order) throw new HttpError(404, "Order not found");
    // Flaw: nothing checks that the order belongs to the user.
    return order;
  }
  if (route === "GET /api/inbox") return inboxes.get(user.id) ?? [];
  if (route === "GET /api/admin/report") {
    if (user.role !== "admin") throw new HttpError(403, "Administrators only");
    return { report: "All parcels were delivered. HACKIN{2c6ee226d5561ea1073a7f9b9e650b12}" };
  }
  throw new HttpError(404, "Not found");
}

createServer(async (request, response) => {
  let status = 200;
  let body;
  try {
    body = await handle(request);
  } catch (error) {
    status = error instanceof HttpError ? error.status : 500;
    body = { error: error instanceof HttpError ? error.message : "Internal error" };
  }
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(`${JSON.stringify(body, null, 2)}\n`);
}).listen(8080);
