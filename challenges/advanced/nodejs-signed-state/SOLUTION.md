# Maintainer notes

## Solution

`state.mjs`:

``` js
import { createHmac, timingSafeEqual } from "node:crypto";
import { MAX_AGE_SECONDS, STATE_SECRET } from "./config.mjs";
import { sendError } from "./errors.mjs";

const sign = (data) => createHmac("sha256", STATE_SECRET).update(data).digest();

export function seal(purpose, user, content) {
  const state = { purpose, user, time: Date.now(), content };
  const data = Buffer.from(JSON.stringify(state)).toString("base64url");
  return `${data}.${sign(data).toString("base64url")}`;
}

export function open(purpose, user, text) {
  const [data, signature, ...rest] = String(text).split(".");
  const received = Buffer.from(signature ?? "", "base64url");
  const expected = sign(data);
  if (rest.length || received.length !== expected.length || !timingSafeEqual(received, expected)) {
    sendError(400, "The state is not valid");
  }
  const state = JSON.parse(Buffer.from(data, "base64url").toString());
  if (state.purpose !== purpose || state.user !== user) sendError(400, "The state is not valid");
  const age = Date.now() - state.time;
  if (age < 0 || age > MAX_AGE_SECONDS * 1000) sendError(400, "The state has expired");
  return state.content;
}
```

`orders.mjs`: the quote becomes `{ id: randomUUID(), item: item.id, quantity, total }`.
`placeOrder` calls `rememberQuote(quote.id)` and refuses with 409 if it returns
`false`, then takes the cost and the supplier from `getItem(quote.item)`.

-   `signature`: the HMAC. The check recalculates the checksum of a changed
    content in several encodings, and moves signatures between states.
-   `binding`: purpose and user in the signed data. A draft with the fields of a
    quote is the attack that a signature alone does not stop.
-   `expiry`: the time in the signed data. The check moves the service's clock
    forward with `clock.mjs`, which replaces `Date`.
-   `replay`: the ID. Remembering the text of the state is not enough, because
    `Buffer.from(..., "base64url")` ignores a trailing `=`, so the same signature can
    be written in more than one way. Checking first and remembering later is not
    enough either, because ten orders arrive at once.
-   `contents`: cost and supplier out of the state. Encrypting the state also
    works.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The
service listens only inside the container and uses only Node.js itself. Its
secret, prices, and suppliers are made up.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes.
