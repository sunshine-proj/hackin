## Scenario

The website of a tea club repeats what visitors type. Since yesterday, a comment
turns the whole page pink. Its author was kind enough to leave it at that.

## The website

The website is running in the lab. Its files are in `~/app`, and changes take
effect as soon as you save them:

| File           | Purpose                                       |
| -------------- | --------------------------------------------- |
| `search.php`   | Searches the teas, and repeats the question   |
| `comments.php` | Stores and shows comments                     |
| `profile.php`  | Shows a member with a link to their website   |

Look at the pages with `curl`. The option `-G` with `--data-urlencode` takes care
of special characters:

``` bash
url=http://127.0.0.1:8080
curl -G $url/search.php --data-urlencode 'text=<b>tea</b>'
curl $url/comments.php --data-urlencode 'name=Lena' --data-urlencode 'text=<b>Hello</b>'
curl -G $url/profile.php --data-urlencode 'website=javascript:alert(1)'
```

A browser would show the first two texts in bold, instead of the characters
`<b>`. In the same way, a visitor could add a program that runs in the browsers
of all the others.

## Editing files

Open a file with `nano`, for example `nano app/search.php`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

Do not remove or refuse any characters. `Milk & honey <3` is a perfectly good
comment, and has to look the same on the page.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
