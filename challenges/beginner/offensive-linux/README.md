## Scenario
A small office keeps its files in one shared account. Its nightly backup script was written in a hurry, the project notes mention an old password, and the board minutes are kept in an encrypted file in the vault.

## Your task
1. Find the archive password in the files under `~/office`, and submit it as the flag of the first objective.
2. Find the retired vault password in the notes, and submit it as the flag of the second objective.
3. Decrypt `~/office/vault/minutes.enc` with the archive password. Submit the flag in the decrypted text as the flag of the third objective.

Use the terminal. Read files with `cat`, and search them with `grep`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Secrets that are written in plain text are readable by anyone who can read the file. A password that protects a file is only as safe as the place where it is kept, and an old password is still a secret.
