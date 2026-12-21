// Stands in for a database. Every function takes a moment, and other requests continue
// during that time. This file needs no change.
import { setTimeout as sleep } from "node:timers/promises";

const users = {
  ada: { id: "ada", balance: 0, settings: { mail: { news: true, receipts: true } } },
  ben: { id: "ben", balance: 0, settings: { mail: { news: true, receipts: true } } },
  root: { id: "root", balance: 0, settings: {}, isAdmin: true },
};
const vouchers = {
  "SPRING-10": { amount: 10, used: false },
  "SUMMER-25": { amount: 25, used: false },
  "AUTUMN-40": { amount: 40, used: false },
};
const payments = new Set();

const delay = () => sleep(5 + Math.random() * 10);

/** Return a user, or undefined. */
export async function getUser(id) {
  await delay();
  return Object.hasOwn(users, id) ? users[id] : undefined;
}

/** Return a copy of a voucher, or undefined. */
export async function getVoucher(code) {
  await delay();
  return Object.hasOwn(vouchers, code) ? { ...vouchers[code] } : undefined;
}

/** Mark a voucher as used. Returns whether this call did it: false if it was used before. */
export async function useVoucher(code) {
  await delay();
  if (!Object.hasOwn(vouchers, code) || vouchers[code].used) return false;
  vouchers[code].used = true;
  return true;
}

/** Remember the ID of a payment. Returns false if it was known before. */
export async function rememberPayment(id) {
  await delay();
  if (payments.has(id)) return false;
  payments.add(id);
  return true;
}

/** Add an amount to the balance of a user. */
export async function addToBalance(userId, amount) {
  await delay();
  users[userId].balance += amount;
}
