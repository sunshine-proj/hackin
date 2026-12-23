## Scenario
The updater reads its settings file with the shell before it checks for updates. Team members can change the settings through the service. Reach it at http://updater:8080 from your terminal.

## Your task
1. Read the root page of http://updater:8080/ and submit the maintenance note.
2. Change the settings so that the check prints the private note, and submit its tag.
3. Change them so that the check prints the private key, and submit its tag.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- A file that the shell reads with . or source is a program, and runs whatever it contains.
- Parse settings as data. Never run them as a shell script.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
