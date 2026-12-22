import { sendError } from "./errors.mjs";
import { open, seal } from "./state.mjs";
import { addOrder, getItem } from "./store.mjs";

/** Work out the price of an order, and return it with the state for placing the order. */
export async function makeQuote(user, { item: itemId, quantity }) {
  const item = await getItem(itemId);
  if (!item || !Number.isInteger(quantity) || quantity < 1 || quantity > 100) {
    sendError(400, "Unknown item, or a quantity that is not 1 to 100");
  }
  // Members pay 10 percent less.
  const total = Math.round(item.price * quantity * (user.member ? 0.9 : 1));
  const quote = {
    item: item.id,
    quantity,
    total,
    cost: item.cost * quantity,
    supplier: item.supplier,
  };
  return { total, state: seal("quote", user.id, quote) };
}

/** Place the order of a quote, at the price of the quote. */
export async function placeOrder(user, state) {
  const quote = open("quote", user.id, state);
  const order = await addOrder({
    user: user.id,
    item: quote.item,
    quantity: quote.quantity,
    total: quote.total,
    margin: quote.total - quote.cost,
    supplier: quote.supplier,
  });
  return { number: order.number, item: order.item, quantity: order.quantity, total: order.total };
}
