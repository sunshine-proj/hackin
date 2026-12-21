## Scenario

An office automated its reports and backups. A new colleague copied the script
for the sales report to use it at home, and with it the password of the
database. You make sure that this cannot happen again.

## The files

Everything is in the directory `office` in your home directory:

| Path                  | Content                                              |
| --------------------- | ---------------------------------------------------- |
| `scripts/report.sh`   | Prints the sales of the day                          |
| `scripts/backup.sh`   | Stores a backup                                      |
| `etc/environment.sh`  | Settings that every user gets when signing in        |
| `history.txt`         | Commands that somebody typed in the past             |
| `public/`             | Files that everybody may read                        |

Try the scripts:

``` bash
sh ~/office/scripts/report.sh
sh ~/office/scripts/backup.sh
```

Both call the program `office-service`. You can give it a secret directly, or the
name of a file that contains it:

``` text
office-service sales --secret SECRET
office-service sales --secret-file FILE
```

The first form has another disadvantage: for a moment, every user of the
computer can see the secret in the list of processes.

## Editing files

Open a file with `nano`, for example `nano office/scripts/report.sh`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.

Each file in the directory `secrets`, which you create in `office`, contains only
the secret itself.

On a real system, you would also replace both secrets. Somebody may have copied
them already, and moving them does not change that.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
