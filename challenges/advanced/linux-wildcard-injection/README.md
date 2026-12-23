## Scenario
The office share keeps the files that the team uploads. Each night the service archives the whole share with one shell command. The command runs in the service's own account, which can read the service's private folder. Reach the service at http://share:8080 from your terminal.

## Your task
1. Read the root page of http://share:8080/ and submit the maintenance note.
2. Make the archive command run a command that copies the private note into /out, and submit the tag in it.
3. Do the same for the private key, and submit its tag.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- A shell expands * into file names before the program runs, so each file name becomes a program argument.
- A program such as tar reads an argument that starts with -- as an option, not as a file name.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
