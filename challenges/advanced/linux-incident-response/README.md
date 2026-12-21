## Scenario

On Monday morning, a shop noticed that its server had contacted an unknown
address during the night. The server was taken off the network. You received a
copy of its files, and prepare them for a new start.

## The files

The copy is in the directory `server` in your home directory. Nothing in it
runs, and nothing you do there affects the lab itself.

| Path                   | Content                                              |
| ---------------------- | ---------------------------------------------------- |
| `var/log/auth.log`     | Sign-ins, and commands run with `sudo`               |
| `root/.ssh/`, `home/`  | Keys that may sign in as root, Anna, or Ben          |
| `etc/`                 | Settings, services, and files that start by themselves |
| `usr/local/bin/`       | The shop's own programs                              |

Next to it, the directory `trusted` contains the original programs of the shop
and their checksums. They come from the developers' computer, which was not
affected.

What the company told you:

-   Anna and Ben are the administrators. They sign in with keys, from the
    addresses 192.0.2.10 and 192.0.2.11, and may also do so as root.
-   The account `backup` was used by the backup server, 192.0.2.30. It gets a key
    before the new start, so it no longer needs a password.
-   The shop runs as `shop.service`, and the backup is started by
    `shop-backup.timer`.

## Tools

`show-ssh-settings` asks a real SSH server which settings it would use for a
connection with the copied configuration:

``` bash
show-ssh-settings anna 192.0.2.10
```

The other tools are the usual ones, such as `grep`, `find`, `stat`, `diff`, and
`sha256sum`.

## Editing files

Open a file with `nano`, for example `nano report.txt`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.
The log is a good place to start, because the time of the break-in helps with
everything else.

After a real break-in, you would install a new server, because you can never be
sure that you found everything. The search is still necessary: without it, the
new server has the same weakness.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
