## Scenario

A company is about to renew its insurance, and the insurer wants to know who has
access to the main server. Nobody can answer that. You received a copy of the
relevant files and prepare the corrected version.

## The files

Everything is in the directory `audit` in your home directory. It is a copy, so
nothing you do here affects the lab itself.

| File          | Content                                                     |
| ------------- | ----------------------------------------------------------- |
| `etc/passwd`  | Accounts: name, password marker, user ID, group ID, comment, home, shell |
| `etc/shadow`  | Passwords: name, hash, and dates                            |
| `etc/group`   | Groups and their members                                    |
| `etc/sudoers` | Who may run which commands as an administrator              |
| `etc/cron.d/` | Jobs that run by themselves, as the user in the sixth field |
| `root/`       | Copies of the programs that the jobs run, with their permissions |

A job that runs `/opt/shop/backup.sh` uses the program whose copy is
`root/opt/shop/backup.sh`.

## Editing files

Open a file with `nano`, for example `nano audit/etc/passwd`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Correct the files, and select **Check my work** after each objective. Work as
you would on a real server: change what is wrong, and leave everything else
alone. The company still needs its accounts and jobs tomorrow.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
