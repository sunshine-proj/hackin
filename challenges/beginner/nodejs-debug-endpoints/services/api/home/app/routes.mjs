import { config, orders, users } from "./data.mjs";
import { sendError } from "./errors.mjs";

const signedIn = (user) => user ?? sendError(401, "Sign in first");

/** GET /v2/orders */
function listOrders(user) {
  const { id } = signedIn(user);
  return orders.filter((order) => order.owner === id);
}

/** POST /v2/orders with {"content": "..."} */
function addOrder(user, order) {
  const { id: owner } = signedIn(user);
  const content = order.content.trim();
  if (!content) sendError(400, "An order needs a content");
  const added = { id: 1001 + orders.length, owner, content };
  orders.push(added);
  return added;
}

/** GET /v1/orders, for the first version of the app. It was replaced two years ago. */
function listAllOrders() {
  return orders;
}

/** GET /health, for the program that watches the service. It needs only the status. */
function health() {
  return { status: "ok", uptime: process.uptime(), config };
}

/** GET /debug, for development */
function debug() {
  return { users, orders, config, versions: process.versions };
}

const routes = {
  "GET /v2/orders": listOrders,
  "POST /v2/orders": addOrder,
  "GET /v1/orders": listAllOrders,
  "GET /health": health,
  "GET /debug": debug,
  "GET /debug/": debug,
};

/** Return the function for a request. */
export function findRoute(method, path) {
  return routes[`${method} ${path}`] ?? (() => sendError(404, "Not found"));
}
