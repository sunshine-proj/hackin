# Maintainer notes

## Solution

-   `tokens`, in `tokens.mjs`:

    ``` js
    export function readToken(token) {
      try {
        const [header, content, signature] = token.split(".");
        if (decode(header).alg !== "HS256") return null;
        const expected = createHmac("sha256", TOKEN_SECRET).update(`${header}.${content}`).digest();
        const received = Buffer.from(signature, "base64url");
        if (received.length !== expected.length || !timingSafeEqual(received, expected)) return null;
        const result = decode(content);
        return result.exp > Date.now() / 1000 ? result : null;
      } catch {
        return null;
      }
    }
    ```

-   `payments`, in `payments.mjs`: refuse a missing or malformed header with 401,
    then a wrong signature, and then a time that differs by more than 300 seconds
    from `Date.now() / 1000`. Add to the balance only if
    `await rememberPayment(payment.id)` returns `true`.
-   `vouchers`, in `vouchers.mjs`:
    `if (!(await useVoucher(code))) sendError(409, "This voucher was used before");`
    before `addToBalance`, and no other call of `useVoucher`.
-   `settings`, in `settings.mjs`, at the start of the loop:
    `if (["__proto__", "constructor", "prototype"].includes(name)) continue;`
-   `body-size`, in `body.mjs`: add up `part.length` in the loop, and call
    `sendError(413, "Too large")` when the sum exceeds `MAX_BYTES`.

The check cannot measure whether signatures are compared in constant time. It
starts its own copy of the service, so it always uses the saved files.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The
service listens only inside the container and uses only Node.js itself. Its
secrets are made up.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes.
