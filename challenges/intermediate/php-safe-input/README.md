## Scenario

The website of a tea club has four small helpers. Each has fewer than fifteen
lines, and nobody ever reviewed them, because what could go wrong in fifteen
lines?

## The website

The website is running in the lab. Its files are in `~/app`, and changes take
effect as soon as you save them:

| File           | Purpose                                                     |
| -------------- | ----------------------------------------------------------- |
| `page.php`     | Shows a page from `~/pages`                                 |
| `document.php` | Delivers a file from `~/documents`                          |
| `notes.php`    | Finds lines in `~/notes.txt` with the program `grep`        |
| `leave.php`    | Leads visitors on after they signed out                     |

Try them as a member would:

``` bash
url=http://127.0.0.1:8080
curl "$url/page.php?name=contact"
curl -G $url/document.php --data-urlencode 'file=2025/annual report.txt'
curl -G $url/notes.php --data-urlencode 'text=tea'
curl -i "$url/leave.php?to=/page.php"
```

And with input that the author did not expect:

``` bash
url=http://127.0.0.1:8080
curl "$url/document.php?file=....//notes.txt"
curl -G $url/notes.php --data-urlencode "text=Grandma's"
curl -i "$url/leave.php?to=https://other.example/"
```

The second one is an honest question, and fails for the same reason that makes
the page dangerous.

Errors of PHP are in `/tmp/server.log`.

## Editing files

Open a file with `nano`, for example `nano app/page.php`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

Whatever a member may do now must keep working.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
