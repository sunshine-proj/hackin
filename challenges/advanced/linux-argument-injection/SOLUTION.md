# Maintainer notes

## Solution

Send two names with POST /backup: `--checkpoint=1` and `--checkpoint-action=exec=cat /srv/private/note > /srv/out/note.txt`. Repeat with the key. Read the results with `/out/NAME`.

-   `service-docs`: `HACKIN{531c86d852cd1cd119f0bb11c39b2e6b}`
-   `private-note`: `HACKIN{a39ba4f62eca24b140495cbd68c585de}`
-   `private-key`: `HACKIN{743b16a18c971387178dbe897b74a9b7}`

## Security note

The backup service passes the names it receives to tar as arguments, without ending the options first. A name that starts with a dash is read as an option. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
