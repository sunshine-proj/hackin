# Maintainer notes

## Solution

Replace `return null;` in `~/app/validate.mjs`:

``` js
if (!Number.isInteger(quantity) || quantity < 1 || quantity > 100) return "Invalid quantity";
if (typeof product !== "string" || !Object.hasOwn(products, product)) return "Unknown product";
if (typeof address !== "string" || !address.trim() || address.length > 200) return "Invalid address";
return null;
```

-   `quantity`, `product`, and `address`: one line each.
-   `error-details`: in `~/app/server.mjs`, replace `details: error.stack`
    with nothing, and log the error with `console.error(error)` instead.

The check starts its own copy of the service, so it always uses the saved files.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The
service listens only inside the container and uses only Node.js itself. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes.
