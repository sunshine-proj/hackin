import { sendError } from "./errors.mjs";
import { addToBalance, getVoucher, useVoucher } from "./store.mjs";

/** POST /vouchers/{code} */
export async function redeemVoucher(user, code) {
  const voucher = await getVoucher(code);
  if (!voucher) sendError(404, "Unknown voucher");
  if (voucher.used) sendError(409, "This voucher was used before");

  await addToBalance(user.id, voucher.amount);
  await useVoucher(code);
  return { added: voucher.amount };
}
