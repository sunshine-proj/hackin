// Stands in for a database. Everything is made up, and lost when the service stops.
import { randomBytes, scryptSync } from "node:crypto";

function hash(password) {
  const salt = randomBytes(16);
  return { salt, key: scryptSync(password, salt, 32) };
}

export const users = new Map([
  ["lena", { id: 1, name: "lena", displayName: "Lena", role: "customer", balance: 0, password: hash("blue-parcel") }],
  ["omar", { id: 2, name: "omar", displayName: "Omar", role: "customer", balance: 0, password: hash("green-parcel") }],
  ["marta", { id: 3, name: "marta", displayName: "Marta", role: "admin", balance: 0, password: hash("grey-parcel") }],
]);

export const orders = new Map([
  [1001, { id: 1001, owner: 1, content: "Teapot", state: "on its way", internalNote: "Fragile" }],
  [1002, { id: 1002, owner: 2, content: "Lamp", state: "delivered", internalNote: "Left with a neighbour" }],
]);

export const payments = new Set();
