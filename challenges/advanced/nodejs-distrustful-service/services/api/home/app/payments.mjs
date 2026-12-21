import { createHmac } from "node:crypto";
import { PAYMENT_SECRET } from "./config.mjs";
import { sendError } from "./errors.mjs";
import { addToBalance, getUser } from "./store.mjs";

/**
 * POST /payments, called by the payment provider. The header Payment-Signature has the
 * form t=1800000000,v1=5f0c... It contains the time in seconds, and the signature of the
 * time, a dot, and the body as it was sent.
 */
export async function receivePayment(body, header) {
  if (header) {
    const [, time, signature] = /^t=(\d+),v1=([0-9a-f]+)$/.exec(header) ?? [];
    const expected = createHmac("sha256", PAYMENT_SECRET).update(`${time}.`).update(body);
    if (signature !== expected.digest("hex")) sendError(401, "Wrong signature");
  }

  const payment = JSON.parse(body.toString());
  if (!(await getUser(payment.user))) sendError(404, "Unknown user");
  await addToBalance(payment.user, payment.amount);
  return { received: payment.id };
}
