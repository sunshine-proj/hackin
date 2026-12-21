# Maintainer notes

## Solution

In `~/app/routes.mjs`:

``` js
const showUser = ({ id, name, displayName, email }) => ({ id, name, displayName, email });
```

-   `profile`: `return showUser(signedIn(user));` in `readProfile`, and
    `return showUser(user);` in `changeProfile`.
-   `people`: in `listUsers`,
    `return users.map(({ id, displayName }) => ({ id, displayName }));`
-   `parcels`: in `listParcels`, after `filter`,
    `.map(({ id, content, state }) => ({ id, content, state }))`

The check starts its own copy of the service, and adds further fields to its
records. A list of forbidden fields therefore fails.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem.
The
service listens only inside the container and uses only Node.js itself. The
tokens are the names of the users, and all data is made up. No port is exposed. The
checks are part of the image, so players cannot change them.

## Limits

256 MiB of memory, half a CPU, and 64 processes.
