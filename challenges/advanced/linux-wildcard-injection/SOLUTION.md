# Maintainer notes

## Solution

Upload a script that copies both secrets into /srv/out, then upload two names that start with -- (a checkpoint and an action that runs `sh share.sh`), and call `/archive`. The output is read with `/out/NAME`.

-   `service-docs`: `HACKIN{d3a04a57f9d1a88a2facfb6a4d95ea4c}`
-   `private-note`: `HACKIN{5da60aa458993ea9a91f968e7249ff9e}`
-   `private-key`: `HACKIN{df0a2d3bc25b20937ccb54714d91ce2b}`

## Security note

The archive command passes the names of the share to tar with a shell glob. Names that start with -- become options for tar, and tar runs a command for each checkpoint. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
