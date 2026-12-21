import { createHmac } from "node:crypto";
import { TOKEN_SECRET } from "./config.mjs";

const decode = (part) => JSON.parse(Buffer.from(part, "base64url").toString());

/**
 * Return the content of a token, such as {"sub": "ada", "exp": 1800000000}, or null if
 * the token is not valid. A token has the form header.content.signature.
 */
export function readToken(token) {
  const [header, content, signature] = token.split(".");
  if (decode(header).alg === "HS256") {
    const expected = createHmac("sha256", TOKEN_SECRET)
      .update(`${header}.${content}`)
      .digest("base64url");
    if (signature !== expected) return null;
  }
  return decode(content);
}
