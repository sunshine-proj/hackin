// Receives requests and calls the other files. This file needs no change.
import { createServer } from "node:http";
import { readBody } from "./body.mjs";
import { RequestError, sendError } from "./errors.mjs";
import { receivePayment } from "./payments.mjs";
import { merge } from "./settings.mjs";
import { getUser } from "./store.mjs";
import { readToken } from "./tokens.mjs";
import { redeemVoucher } from "./vouchers.mjs";

async function findUser(request) {
  const token = /^Bearer (\S+)$/.exec(request.headers.authorization ?? "")?.[1];
  const user = token && (await getUser(readToken(token)?.sub));
  return user || sendError(401, "Sign in first");
}

function parse(body) {
  try {
    return Object(JSON.parse(body.toString() || "{}"));
  } catch {
    sendError(400, "The content must be JSON");
  }
}

async function handle(request) {
  const route = `${request.method} ${request.url}`;
  const body = await readBody(request);
  if (route === "POST /payments") {
    return receivePayment(body, request.headers["payment-signature"]);
  }

  const user = await findUser(request);
  if (route === "GET /me") {
    return { id: user.id, balance: user.balance, language: user.settings.language ?? "en" };
  }
  if (route === "GET /settings") return user.settings;
  if (route === "PATCH /settings") return merge(user.settings, parse(body));
  if (route === "GET /admin") {
    return user.isAdmin ? { message: "Welcome" } : sendError(403, "Administrators only");
  }
  const voucher = /^POST \/vouchers\/([A-Z0-9-]+)$/.exec(route);
  if (voucher) return redeemVoucher(user, voucher[1]);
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
  // Throw away what is left of a body that was not read to its end.
  request.resume();
});

server.listen(Number(process.env.PORT ?? 8080), "127.0.0.1");
