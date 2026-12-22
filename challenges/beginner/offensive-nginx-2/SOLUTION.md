# Maintainer notes

## Solution

``` bash
curl -s -H 'Host: test.tea.example' http://127.0.0.1:8080/
curl -s -H 'Host: test.tea.example' http://127.0.0.1:8080/notes.txt
curl -s -H 'Host: test.tea.example' http://127.0.0.1:8080/staff/
```

-   `test-site`: `HACKIN{78405d2673f26395e4a9eaba2d532d9c}`, on the home page of the test name.
-   `test-notes`: `HACKIN{273a516768a8a58a59be19489bf7bb78}`, in `test/notes.txt`.
-   `staff-page`: `HACKIN{7defdd8c2051e12f37f5182015ef5608}`, in `test/staff/index.html`.

The public home page has a comment that names the test website.

## Security note

The names and tokens are made up. The test website has no access rule, which
is the weakness. nginx runs as uid 101 with a read-only root filesystem, no
capabilities, and no network route. The defensive partner
`beginner-nginx-virtual-hosts-001` covers the repair.
