# Maintainer notes

## Solution

-   `page-source`: view the source of `/` and read the comment.
    `HACKIN{3d0b282fe44c34beb11189bd387db739}`
-   `response-header`: read the `X-Welcome` header of `/`, for example with
    `curl -I`. `HACKIN{a5983e89b13a4c43ed8436fec865380f}`
-   `hidden-page`: `/robots.txt` lists `/staff-only.html`, which contains the
    flag. `HACKIN{2d9c2b4225a7836a678bd50cc35b8507}`

## Security note

One static nginx server without dynamic code or known vulnerabilities. Players
reach port 8080 through the lab proxy. It runs as uid 101 without
capabilities, on a read-only filesystem with 8 MiB of tmpfs.
