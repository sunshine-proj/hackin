# Maintainer notes

## Solution

``` bash
grep -rh ARCHIVE_PASSWORD ~/office      # scripts/backup.sh
grep -rhi retired ~/office              # projects/move.txt
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:'HACKIN{21423e516c1259a495add93b5e95fc35}' -in ~/office/vault/minutes.enc | tail -1
```

-   `readable-password`: `HACKIN{21423e516c1259a495add93b5e95fc35}`, in `services/server/home/office/scripts/backup.sh`.
-   `retired-password`: `HACKIN{4b6c1e1902b5ec3295b13759f8c4cee8}`, in `services/server/home/office/projects/move.txt`.
-   `vault-minutes`: `HACKIN{001e7977f352acfa77a86395f36886d4}`, in `services/server/home/office/vault/minutes.enc`,
    encrypted with AES-256-CBC and PBKDF2. The plain text is not stored anywhere in the image.

## Security note

The passwords and the minutes are made up. The lab runs as uid 1000 with a
read-only root filesystem, no capabilities, no network route, and no published
port. The defensive partner `beginner-linux-permissions-001` and
`beginner-linux-secret-storage-001` cover the repair.
