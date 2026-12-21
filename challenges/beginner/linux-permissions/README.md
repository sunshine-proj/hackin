## Scenario

You have taken over a small file server. Whenever something did not work, the
previous administrator ran `chmod 777` until it did. An audit is due tomorrow.

## Your task

Everything is in the directory `server` in your home directory. Bring its
permissions in order, one objective at a time, and select **Check my work**
after each. You do not have to change the content of any file.

Useful commands:

| Command                     | What it does                                    |
| --------------------------- | ----------------------------------------------- |
| `ls -l`, `ls -ld directory` | Show permissions of files, or of a directory    |
| `find server -perm /o+w`    | List what other users can write to              |
| `chmod o-w file`            | Take write permission away from others          |
| `chmod 640 file`            | Set all permissions at once                     |

In numbers, read is 4, write is 2, and execute is 1. The three digits stand for
the owner, the group, and everybody else.

The lab does not run programs from your home directory, whatever their
permissions are. This is a second line of defense that many servers use as well.
To try the backup script, type `sh server/scripts/backup.sh`.

An objective can become undone by a later change, so think before you use
`chmod -R` on the whole directory.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
