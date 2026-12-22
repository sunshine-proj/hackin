// Receives requests and calls the other files. This file needs no change.
import { createServer } from "node:http";
import { RequestError, sendError } from "./errors.mjs";
import { makeQuote, placeOrder } from "./orders.mjs";
import { open, seal } from "./state.mjs";
import { findUser, listItems, listOrders } from "./store.mjs";

async function readJson(request) {
  const parts = [];
  let size = 0;
  for await (const part of request) {
    size += part.length;
    if (size > 16_384) sendError(413, "Too large");
    parts.push(part);
  }
  try {
    return Object(JSON.parse(Buffer.concat(parts).toString() || "{}"));
  } catch {
    sendError(400, "The content must be JSON");
  }
}

async function handle(request) {
  const token = /^Bearer (\S+)$/.exec(request.headers.authorization ?? "")?.[1];
  const user = (token && (await findUser(token))) || sendError(401, "Sign in first");
  const route = `${request.method} ${request.url}`;
  const body = await readJson(request);

  if (route === "GET /items") return listItems();
  if (route === "POST /quotes") return makeQuote(user, body);
  if (route === "POST /orders") return placeOrder(user, body.state);
  if (route === "GET /orders") {
    const own = await listOrders(user.id);
    return own.map(({ number, item, quantity, total }) => ({ number, item, quantity, total }));
  }
  // The shop's own report, with what each order earned and whom to pay.
  if (route === "GET /report") {
    return user.isAdmin ? listOrders() : sendError(403, "Administrators only");
  }
  // Drafts of a message for a gift, which the client keeps until the order.
  if (route === "POST /drafts") return { state: seal("draft", user.id, body) };
  if (route === "POST /drafts/open") return open("draft", user.id, body.state);
  sendError(404, "Not found");
}

const server = createServer(async (request, response) => {
  let status = 200;
  let content;
  try {
    content = await handle(request);
  } catch (error) {
    status = error instanceof RequestError ? error.status : 500;
    content = { error: error instanceof RequestError ? error.message : "Internal error" };
    if (status === 500) console.error(error);
  }
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(content));
  request.resume();
});

server.listen(Number(process.env.PORT ?? 8080), "127.0.0.1");
