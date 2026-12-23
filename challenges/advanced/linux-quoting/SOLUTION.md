# Maintainer notes

## Solution

GET `/list` with `dir=$(cat /srv/private/note)`. ls reports the name it cannot find, which is the flag. Repeat with the key.

-   `service-docs`: `HACKIN{873eabd4c7c95b072a2efbd6cd61758c}`
-   `private-note`: `HACKIN{bde3d3f1f472d4ef89625415a35b8e6b}`
-   `private-key`: `HACKIN{0d7ec463e5d50cb9326d61a7cb3841fd}`

## Security note

The listing service escapes double quotes in the folder name, but leaves $( ) and backquotes, which the shell still runs inside the quotes. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
