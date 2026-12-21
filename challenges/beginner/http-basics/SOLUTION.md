# Maintainer notes

## Solution

Set `LAB` to the lab's address.

-   `redirect`: `curl -i $LAB/news` and read `X-Editor-Note`. `HACKIN{cf37d78db792469e0eede0c1ed36c0ff}`
-   `method`: `curl -X POST $LAB/door`. `HACKIN{6078749a181061efa54d17e84b491019}`
-   `referer`: `curl -H 'Referer: http://partner.example/' $LAB/lounge`.
    `HACKIN{427b83900bc8e580a9b290a6c9d2c8a2}`
-   `cookie`: `curl -b membership=gold $LAB/members`. `HACKIN{5c092144ccffed8d194311e7546de765}`

## Security note

A static nginx configuration without dynamic code. Players reach port 8080
through the lab proxy. The server runs as uid 101 without capabilities, on a
read-only filesystem with 8 MiB of tmpfs.

## Limits

64 MiB of memory, a quarter of a CPU, and 32 processes.
