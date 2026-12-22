// Stands in for a database. Every function takes a moment, and other requests continue
// during that time. This file needs no change.
import { setTimeout as sleep } from "node:timers/promises";

const users = {
  ada: { id: "ada", member: false },
  ben: { id: "ben", member: true },
  root: { id: "root", member: false, isAdmin: true },
};
const tokens = { "lab-token-ada": "ada", "lab-token-ben": "ben", "lab-token-root": "root" };

// Prices and costs in cents. What the shop pays, and to whom, is its own business.
const items = {
  "green-tea": { id: "green-tea", name: "Green tea, 100 g", price: 1250, cost: 410, supplier: "Uji Leaf Ltd" },
  teapot: { id: "teapot", name: "Teapot, 0.8 l", price: 3900, cost: 1120, supplier: "Clayworks Seto" },
};
const orders = [];
const quotes = new Set();

const delay = () => sleep(5 + Math.random() * 10);

/** Return the user who has this token, or undefined. */
export async function findUser(token) {
  await delay();
  return Object.hasOwn(tokens, token) ? users[tokens[token]] : undefined;
}

/** Return all items, without what they cost the shop. */
export async function listItems() {
  await delay();
  return Object.values(items).map(({ id, name, price }) => ({ id, name, price }));
}

/** Return an item with everything that the shop knows about it, or undefined. */
export async function getItem(id) {
  await delay();
  return Object.hasOwn(items, id) ? { ...items[id] } : undefined;
}

/** Remember the ID of a quote. Returns whether this call did it: false if it was known before. */
export async function rememberQuote(id) {
  await delay();
  if (quotes.has(id)) return false;
  quotes.add(id);
  return true;
}

/** Store an order, and return it with its number. */
export async function addOrder(order) {
  await delay();
  const stored = { number: orders.length + 1, ...order };
  orders.push(stored);
  return stored;
}

/** Return the orders of one user, or of everybody. */
export async function listOrders(userId) {
  await delay();
  return orders.filter((order) => userId === undefined || order.user === userId);
}
