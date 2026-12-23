## Scenario
A small backup service packs the office documents into one archive. Each request names a file to add, and the service passes that name to tar. The service runs in its own account, which can read its private folder. Reach it at http://backup:8080 from your terminal.

## Your task
1. Read the root page of http://backup:8080/ and submit the maintenance note.
2. Make the service write the private note into /out, and submit the tag in it.
3. Do the same for the private key, and submit its tag.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- A program reads an argument that starts with a dash as an option, even where it expects a file name.
- Always end the options with -- before user-supplied names, and check the names before you pass them on.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
