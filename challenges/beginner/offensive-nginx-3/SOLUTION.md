# Maintainer notes

## Solution

``` bash
curl -si http://127.0.0.1:8080/ | grep -i x-editor
curl -si http://127.0.0.1:8080/shop/ | grep -i x-build
curl -si http://127.0.0.1:8080/shop/ | grep -i x-internal
curl -s http://127.0.0.1:8083/
```

-   `editor-note`: `HACKIN{8b83cfb40c26d9d23657abb2834b63bd}`, in the header `X-Editor-Note`.
-   `build-header`: `HACKIN{7ae9a05fa5c4c817239a201f218d77ef}`, in the header `X-Build` of the shop service.
-   `internal-statistics`: `HACKIN{2f373a2a765afd795ee0d189f80f833a}`, on the page of 127.0.0.1:8083, which the header `X-Internal-Service` names.

## Security note

The headers, tokens, and service are made up. The internal service listens on
127.0.0.1 only. nginx runs as uid 101 with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`beginner-nginx-response-headers-001` covers the repair.
