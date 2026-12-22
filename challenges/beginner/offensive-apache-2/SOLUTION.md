# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/drafts/
curl -s http://127.0.0.1:8080/drafts/press-release.txt
curl -s http://127.0.0.1:8080/drafts/archive/2019-notes.txt
curl -s http://127.0.0.1:8080/drafts/review.html
```

-   `press-draft`: `HACKIN{5dd965192390c7eddffe634688dc97ca}`, in `site/drafts/press-release.txt`.
-   `archive-listing`: `HACKIN{397739ec5b9eb9d4aa9760bcd7d48880}`, in `site/drafts/archive/2019-notes.txt`.
-   `review-comment`: `HACKIN{d08fd4533831c32631d10cf48948ae8b}`, in an HTML comment of `site/drafts/review.html`.

## Security note

The drafts and references are made up. `Options Indexes` on the drafts folder
is the weakness. Apache runs as uid 1000 with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`beginner-apache-tidy-server-001` covers the repair.
