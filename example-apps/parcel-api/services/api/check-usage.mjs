import assert from "node:assert/strict";
import { createHmac } from "node:crypto";

async function send(method, path, { token, content, headers = {} } = {}) {
  const response = await fetch(`http://127.0.0.1:8080${path}`, {
    method,
    headers: { ...(token && { Authorization: `Bearer ${token}` }), ...headers },
    body: content && JSON.stringify(content),
    signal: AbortSignal.timeout(2000),
  });
  return [response.status, await response.json()];
}
const signIn = async (name, password) =>
  (await send("POST", "/login", { content: { name, password } }))[1].token;

const lena = await signIn("lena", "blue-parcel");
const marta = await signIn("marta", "grey-parcel");
assert.equal(await signIn("lena", "wrong"), undefined);

const [, before] = await send("GET", "/me", { token: lena });
assert.deepEqual(Object.keys(before), ["id", "name", "displayName", "role", "balance"]);
const [, changed] = await send("PATCH", "/me", { token: lena, content: { displayName: "Lena E.", role: "admin" } });
assert.equal(changed.displayName, "Lena E.");
assert.equal(changed.role, "customer");

const [, orders] = await send("GET", "/orders", { token: lena });
assert.deepEqual(orders, [{ id: 1001, content: "Teapot", state: "on its way" }]);
assert.equal((await send("GET", "/orders/1001", { token: lena }))[0], 200);
assert.equal((await send("GET", "/orders/1002", { token: lena }))[0], 404);
assert.equal((await send("GET", "/report", { token: marta }))[0], 200);
assert.equal((await send("GET", "/report", { token: lena }))[0], 403);
assert.equal((await send("GET", "/me"))[0], 401);

const content = { id: `payment-${Date.now()}`, user: "lena", amount: 20 };
const time = Math.floor(Date.now() / 1000);
const signature = createHmac("sha256", "lab-payment-secret")
  .update(`${time}.${JSON.stringify(content)}`)
  .digest("base64url");
const headers = { "Payment-Signature": `t=${time},v1=${signature}` };
for (let i = 0; i < 2; i++) {
  assert.equal((await send("POST", "/payments", { content, headers }))[0], 200);
}
assert.equal((await send("POST", "/payments", { content }))[0], 401);
assert.equal((await send("GET", "/me", { token: lena }))[1].balance, before.balance + 20);
