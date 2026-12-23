# Maintainer notes

## Solution

`cat ~/welcome.txt`, then `cat ~/shift.log` for the code, then `cat /srv/archive/handover-4cf665a7dd4e.txt`, then `cat /srv/archive/keys-fe82952a.txt`.

-   `welcome`: `HACKIN{719db9105488643eeb51555aed0b6e6d}`
-   `handover`: `HACKIN{4a7fdfe1b3b7b4b97a8107e5ad64e5b9}`
-   `keys`: `HACKIN{1a7fe80e2b3adcc44facbe9ae404fa9c}`

## Security note

The archive folder has execute permission for others but not read permission, so its files can be read by name while the folder cannot be listed. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
