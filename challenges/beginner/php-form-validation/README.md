## Scenario

A tea shop sold twelve teapots for a total of twelve cents. The form on its website
has a fixed price and allows only sensible quantities, so the owner suspects
magic. You suspect the form.

## The website

The website is running in the lab. Its files are in `~/app`, and changes take
effect as soon as you save them:

| File          | Purpose                                                   |
| ------------- | --------------------------------------------------------- |
| `index.php`   | Shows the form                                            |
| `order.php`   | Receives the order. This is where you work                |
| `catalog.php` | Contains products and ways of delivery. It needs no change |

A browser follows the rules of a form, but nobody has to use a browser:

``` bash
url=http://127.0.0.1:8080/order.php
curl $url -d product=teapot -d price=39 -d quantity=2 -d delivery=standard
curl $url -d product=teapot -d price=0.01 -d quantity=12 -d delivery=free
```

The function `refuse` in `order.php` ends a request with status 400 and a message.

## Editing files

Open a file with `nano`, for example `nano app/order.php`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

Valid orders must be accepted as before. A field can be missing, or arrive as a
list instead of a text, so check that too.

The limits in the form are still useful. They help honest customers to notice
mistakes early.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
