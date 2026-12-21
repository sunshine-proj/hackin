import { scryptSync, timingSafeEqual } from "node:crypto";
import { orders, payments, users } from "./data.mjs";
import { createToken, isSignature, sign } from "./tokens.mjs";

const PAYMENT_SECRET = "lab-payment-secret"; // A real service reads it from outside the code.
const MAX_AGE_SECONDS = 300;

export class RequestError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}
const fail = (status, message) => {
  throw new RequestError(status, message);
};
// Lists the fields that are sent, so that new internal ones stay internal.
const showUser = ({ id, name, displayName, role, balance }) => ({ id, name, displayName, role, balance });
const showOrder = ({ id, content, state }) => ({ id, content, state });

export function signIn({ name, password }) {
  const user = users.get(name);
  const valid =
    user &&
    typeof password === "string" &&
    timingSafeEqual(scryptSync(password, user.password.salt, 32), user.password.key);
  return valid ? { token: createToken(user) } : fail(401, "Wrong name or password");
}

export const readProfile = (user) => showUser(user);

export function changeProfile(user, { displayName }) {
  if (typeof displayName !== "string" || !displayName.trim() || displayName.length > 50) {
    fail(400, "This name is not possible");
  }
  user.displayName = displayName;
  return showUser(user);
}

export const listOrders = (user) =>
  [...orders.values()].filter((order) => order.owner === user.id).map(showOrder);

export function readOrder(user, id) {
  const order = orders.get(id);
  return order?.owner === user.id ? showOrder(order) : fail(404, "Not found");
}

export const report = (user) =>
  user.role === "admin" ? { orders: orders.size } : fail(403, "Administrators only");

/** Called by the payment provider. Its signature covers the time, a dot, and the body. */
export function receivePayment(body, header) {
  const [, time, signature] = /^t=(\d+),v1=([\w-]+)$/.exec(header ?? "") ?? fail(401, "No signature");
  const signed = Buffer.concat([Buffer.from(`${time}.`), body]);
  if (!isSignature(signature, sign(PAYMENT_SECRET, signed))) fail(401, "Wrong signature");
  if (Math.abs(Date.now() / 1000 - Number(time)) > MAX_AGE_SECONDS) fail(401, "Too old");
  const { id, user, amount } = JSON.parse(body.toString());
  if (!users.has(user)) fail(404, "Unknown user");
  // The provider repeats a message that got no answer, so this is not an error.
  if (!payments.has(id)) {
    payments.add(id);
    users.get(user).balance += amount;
  }
  return { received: id };
}
