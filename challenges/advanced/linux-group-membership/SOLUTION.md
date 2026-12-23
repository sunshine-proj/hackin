# Maintainer notes

## Solution

`cat ~/welcome.txt`, then `id` to see the group ops, `cat /srv/ops/rotation.txt`, and `cat /srv/ops/vault/key.txt`.

-   `welcome`: `HACKIN{711e7db42abb09649360d940c7da5ce2}`
-   `handover`: `HACKIN{0841dcbcee383d1c4044b9f9968e52df}`
-   `keys`: `HACKIN{3a0556611e3d7bc2819bd53b6111b820}`

## Security note

The contractor keeps membership of the operations group, so the group's permissions still allow reading the rotation and the vault. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
