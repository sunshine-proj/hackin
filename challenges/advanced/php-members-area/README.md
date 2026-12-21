## Scenario

A tea club has an area for its members. After you repaired its database queries,
the club asked for a second look, "just to be sure". You read the code, and it
becomes a long afternoon.

## The application

The website is running in the lab. Its files are in `~/app`, and changes take
effect as soon as you save them:

| File                        | Purpose                                         |
| --------------------------- | ----------------------------------------------- |
| `common.php`                | Database and helpers. It needs no change        |
| `register.php`              | Adds a member                                   |
| `login.php`, `logout.php`   | Sign-in and sign-out                            |
| `email.php`                 | Shows and changes a member's address            |
| `upload.php`                | Stores a picture in `uploads`                   |
| `design.php`                | Remembers a light or dark design in a cookie    |
| `report.php`                | Counts the members. It needs no change          |

`curl` can play a browser. The options `-c` and `-b` save and send cookies:

``` bash
url=http://127.0.0.1:8080
curl -c jar -b jar $url/login.php -d name=lena -d password=blue-teacup
curl -c jar -b jar $url/email.php
curl -c jar -b jar $url/email.php -d email=lena@new.example
curl -c jar -b jar $url/upload.php -F 'picture=@app/index.php;type=image/png;filename=me.php'
curl $url/uploads/me.php
```

The last two commands upload a program as a picture and run it.

PHP writes its errors to `/tmp/server.log`. The function `stop` in `common.php`
ends a request with a status and a message.

## Editing files

Open a file with `nano`, for example `nano app/login.php`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Repair the pages in any order, and select **Check my work** after each objective.
Members must notice nothing: the pages keep their addresses, fields, and answers.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
