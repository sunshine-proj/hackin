import { sendError } from "./errors.mjs";

/** The largest body that the service accepts, in bytes. */
export const MAX_BYTES = 64 * 1024;

/** Read the body of a request, and return it as a Buffer. */
export async function readBody(request) {
  const parts = [];
  for await (const part of request) parts.push(part);
  return Buffer.concat(parts);
}
