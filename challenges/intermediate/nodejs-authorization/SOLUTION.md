# Maintainer notes

## Solution

In `~/app/routes.mjs`:

``` js
const mayRead = (user, document) =>
  document.owner === user.id || document.sharedWith.includes(user.id);
```

-   `read-access`, in `readDocument` after the document is loaded:
    `if (!document || !mayRead(user, document)) sendError(404, "Not found");`
-   `write-access`, in `changeDocument`: the same line, followed by
    `if (document.owner !== user.id) sendError(403, "Only the owner may do this");`
-   `own-profile`, in `changeProfile`, instead of `Object.assign`:
    `if (typeof changes.displayName === "string") user.displayName = changes.displayName;`
-   `administration`, in `listUsers`:
    `if (user.role !== "admin") sendError(403, "Administrators only");`

The check starts its own copy of the service, so it always uses the saved files.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The
service listens only inside the container and uses only Node.js itself. The
tokens are the names of the users, because signing in is not the subject here. No
port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

256 MiB of memory, half a CPU, and 64 processes.
