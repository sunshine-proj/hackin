# Maintainer notes

## Solution

PUT `CHANNEL=$(cat /srv/private/note)` to `/settings`, then POST `/check`. Repeat with the key.

-   `service-docs`: `HACKIN{bf3ceb4a53d4f67d5e30f40c94656875}`
-   `private-note`: `HACKIN{5c7185c45c1de39d213bf161f3f540f5}`
-   `private-key`: `HACKIN{02ce7232bc87e49c0737704a7b684957}`

## Security note

The updater reads its settings file with the shell, so a setting that contains a command substitution runs that command. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
