## Scenario
Colleagues send the office storage service archives of their files, and read them back by name. The service unpacks each archive into a folder of its own. Its account can read the private folder, /srv/private. Reach the service at http://store:8080 from your terminal.

## Your task
1. Read the root page of http://store:8080/ and submit the maintenance note.
2. Make an archive with a link to /srv/private/note, upload it, read the link back, and submit the tag in it.
3. Do the same for /srv/private/key, and submit its tag.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- tar stores a symbolic link as a link, and does not copy the file that it points to.
- A service that follows links when it serves a file can serve files outside the folder that it means to serve.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
