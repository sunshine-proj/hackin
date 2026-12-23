# Maintainer notes

## Solution

Create `ln -s /srv/private/note note.txt`, pack it with `tar -cf`, and POST it to `/import`. Read `/item/N/note.txt`. Repeat for the key.

-   `service-docs`: `HACKIN{b332687d704e91bb6281eef790b668e9}`
-   `private-note`: `HACKIN{82e494d31cbeee7afbb4368c37d03191}`
-   `private-key`: `HACKIN{0a761f5d70e149b8dbd8e841dfb52f0c}`

## Security note

The storage service unpacks archives with tar, which keeps links as links, and then reads files by name, following links to any path. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
