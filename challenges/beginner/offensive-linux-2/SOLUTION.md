# Maintainer notes

## Solution

``` bash
env | grep OFFICE_API_TOKEN      # set by ~/.bashrc, read by ~/.bash_profile
cat ~/.bash_history              # the command with --token
alias                            # sales-login, defined in ~/.bashrc
```

-   `environment-secret`: `HACKIN{7f9dcbc995ed9049e9f8ad9dbd2f7aa7}`. `~/.bashrc` exports `OFFICE_API_TOKEN`. Login shells
    read it through `~/.bash_profile`.
-   `history-secret`: `HACKIN{8e366aacf464afad0ae34b4f7200bdb3}`, in `~/.bash_history` as an option of a command.
-   `alias-secret`: `HACKIN{c3f1a65c4415d13155e73b0c4e59aa38}`, in the alias `sales-login` of `~/.bashrc`.

## Security note

The tokens are made up. The lab runs as uid 1000 with a read-only root
filesystem, no capabilities, no network route, and no published port. The
defensive partner `beginner-linux-secret-storage-001` covers the repair.
