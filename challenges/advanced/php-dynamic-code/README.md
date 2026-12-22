## Scenario

The developer of a tea shop loves short code. Why write a `switch` with four
cases, if PHP can call a function by its name? Why read every parameter, if
`extract()` reads them all? The shop's database password was found on a forum
this morning.

## The website

The website is running in the lab. Its files are in `~/app`, and changes take
effect as soon as you save them:

| File          | Purpose                                                       |
| ------------- | ------------------------------------------------------------- |
| `format.php`  | Shows a text in capitals, small letters, or backwards         |
| `export.php`  | Exports the orders of the day, with classes from `exports.php` |
| `sort.php`    | Lists the teas by name or by price                            |
| `preview.php` | Shows the price list in a color and size                      |

`~/config.php` contains the shop's settings. Try the pages as the staff do:

``` bash
url=http://127.0.0.1:8080
curl "$url/format.php?as=ucwords&text=green+tea"
curl "$url/export.php?format=json"
curl "$url/sort.php?by=price"
curl "$url/preview.php?color=red&size=18"
curl -b card=TEA-4711 "$url/preview.php"
```

And as somebody who read the code:

``` bash
url=http://127.0.0.1:8080
curl "$url/format.php?as=readfile&text=/home/player/config.php"
curl "$url/export.php?format=backup"
curl -G $url/sort.php --data-urlencode "by=name'] . print('hello') . \$a['name"
curl "$url/preview.php?isMember=1"
```

Errors of PHP are in `/tmp/server.log`.

## Editing files

Open a file with `nano`, for example `nano app/format.php`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.
Everything that the staff and members do now must keep working, with the same
results.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
