// Receives requests, finds the user, and calls the functions in routes.mjs.
import { createServer } from "node:http";
import { users } from "./data.mjs";
import * as routes from "./routes.mjs";
import { readToken } from "./tokens.mjs";

const MAX_BYTES = 10_000;

async function readBody(request) {
  const parts = [];
  let size = 0;
  for await (const part of request) {
    size += part.length;
    if (size > MAX_BYTES) throw new routes.RequestError(413, "Too large");
    parts.push(part);
  }
  return Buffer.concat(parts);
}

function parse(body) {
  try {
    return Object(JSON.parse(body.toString() || "{}"));
  } catch {
    throw new routes.RequestError(400, "The content must be JSON");
  }
}

async function handle(request) {
  const route = `${request.method} ${request.url}`;
  if (route === "GET /health") return { status: "ok" };
  const body = await readBody(request);
  if (route === "POST /payments") {
    return routes.receivePayment(body, request.headers["payment-signature"]);
  }
  if (route === "POST /login") return routes.signIn(parse(body));

  const token = /^Bearer ([\w.-]+)$/.exec(request.headers.authorization ?? "")?.[1];
  const user = token && users.get(readToken(token));
  if (!user) throw new routes.RequestError(401, "Sign in first");
  if (route === "GET /me") return routes.readProfile(user);
  if (route === "PATCH /me") return routes.changeProfile(user, parse(body));
  if (route === "GET /orders") return routes.listOrders(user);
  if (route === "GET /report") return routes.report(user);
  const order = /^GET \/orders\/(\d{1,9})$/.exec(route);
  if (order) return routes.readOrder(user, Number(order[1]));
  throw new routes.RequestError(404, "Not found");
}

createServer(async (request, response) => {
  let status = 200;
  let content;
  try {
    content = await handle(request);
  } catch (error) {
    status = error instanceof routes.RequestError ? error.status : 500;
    content = { error: status === 500 ? "Internal error" : error.message };
    if (status === 500) console.error(error);
  }
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(content));
  request.resume();
}).listen(8080);
