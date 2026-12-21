# Maintainer notes

## Solution

-   `debug`, in `routes.mjs`: remove both lines with `/debug` from `routes`, and the
    function `debug`.
-   `old-version`, in `routes.mjs`: remove the line with `/v1/orders`, and the function
    `listAllOrders`.
-   `health`, in `routes.mjs`: `return { status: "ok" };`
-   `errors`, in `errors.mjs`: `return [500, { error: "Internal error" }];` as the last
    line of `answerError`.

The check starts its own copy of the service, so it always uses the saved files.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
The
service listens only inside the container and uses only Node.js itself. The
tokens are the names of the users, and the password is made up. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

256 MiB of memory, half a CPU, and 64 processes.
