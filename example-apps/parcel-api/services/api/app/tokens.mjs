import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";

const SECRET = randomBytes(32); // New at every start, which ends all sessions.
const LIFETIME_SECONDS = 3600;

/** The HMAC of a text or Buffer. */
export const sign = (secret, content) => createHmac("sha256", secret).update(content).digest();

/** Compare a signature that was sent in base64url with the right one. */
export function isSignature(sent, expected) {
  const received = Buffer.from(sent ?? "", "base64url");
  return received.length === expected.length && timingSafeEqual(received, expected);
}

export function createToken(user) {
  const exp = Math.floor(Date.now() / 1000) + LIFETIME_SECONDS;
  const content = Buffer.from(JSON.stringify({ sub: user.name, exp })).toString("base64url");
  return `${content}.${sign(SECRET, content).toString("base64url")}`;
}

/** Return the name in a valid token, or null. */
export function readToken(token) {
  const [content, signature] = token.split(".");
  if (!isSignature(signature, sign(SECRET, content))) return null;
  const { sub, exp } = JSON.parse(Buffer.from(content, "base64url").toString());
  return exp > Date.now() / 1000 ? sub : null;
}
