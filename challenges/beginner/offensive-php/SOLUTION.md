# Maintainer notes

## Solution

``` bash
curl -sG --data-urlencode 'search=<b>' http://127.0.0.1:8080/
curl -s -d 'comment=<img src=x>' http://127.0.0.1:8080/comments && curl -s http://127.0.0.1:8080/comments
curl -sG --data-urlencode 'search=x"y' http://127.0.0.1:8080/
```

-   `search-markup`: `HACKIN{457489f2b1c9a1bf0e6bf8c8d3ab0c17}`, in `services/web/app/index.php`, shown for text with `<`.
-   `comment-picture`: `HACKIN{42fd1736b0fb991760ab657b48c9a2ef}`, shown for comments with `<img`.
-   `search-quote`: `HACKIN{d98de923810bde6d2b82c24bde08bb9e}`, shown for text with `"`.

The notes are a debug branch that the moderation tool was meant to show only for
pictures, and that also shows for other markup.

## Security note

The notes are made up. The lab has no browser, so no script runs. PHP's
built-in server listens on 127.0.0.1 inside the container, with a read-only root
filesystem, no capabilities, and no network route. The defensive partner
`beginner-php-output-escaping-001` covers the repair.
