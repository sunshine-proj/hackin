## Scenario

A small archive keeps decades of reports on one Linux server. The previous
administrator left in a hurry, and nobody is sure where everything is. You have
an ordinary account named `player`.

## How to work

Start the lab and use the terminal on this page. These commands are enough:

| Command          | What it does                                      |
| ---------------- | ------------------------------------------------- |
| `pwd`            | Show the directory you are in                     |
| `cd /srv`        | Go to a directory                                 |
| `ls`, `ls -l`    | List files, with details                          |
| `cat file`       | Show a file                                       |
| `find directory` | List everything below a directory, with filters   |
| `chmod u+r file` | Let the owner of a file read it                   |
| `id`             | Show who you are                                  |

A line of `ls -l` looks like this:

``` text
-rw-r----- 1 marta staff 120 Dec  1 10:00 report.txt
```

The first character is the type: `-` for a file, `d` for a directory. Then come
three groups of permissions: for the owner (`marta`), for the group (`staff`),
and for everybody else. In each group, `r` is read, `w` is write, and `x` is
execute.

## Your task

Find the four flags listed in the objectives. You can do them in any order.
Begin with `cat welcome.txt`.

The bonus objective has no flag. When you think you are done, select **Check my
work**, and the platform looks at the file.

## Scope

Work only inside this lab. You do not need an administrator account, and there
is no way to get one.

## If something breaks

Reset the lab. Your home directory then returns to its original state.
