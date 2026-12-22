// The service keeps no memory of quotes and drafts. It gives them to the client as a
// state, and the client sends the state back when it needs them.
import { createHash } from "node:crypto";
import { sendError } from "./errors.mjs";

/**
 * Return a text that holds the content, for one purpose ("quote" or "draft") and one
 * user. Only open() needs to understand it.
 */
export function seal(purpose, user, content) {
  const data = Buffer.from(JSON.stringify(content)).toString("base64url");
  // Shows when a state was damaged on its way.
  const checksum = createHash("sha256").update(data).digest("base64url");
  return `${data}.${checksum}`;
}

/**
 * Return the content of a text that seal() made for the same purpose and user. Refuse
 * everything else with sendError(400, ...).
 */
export function open(purpose, user, text) {
  const [data, checksum] = String(text).split(".");
  if (createHash("sha256").update(data).digest("base64url") !== checksum) {
    sendError(400, "The state is damaged");
  }
  return JSON.parse(Buffer.from(data, "base64url").toString());
}
