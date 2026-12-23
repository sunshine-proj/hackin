## Scenario
The jobs service runs small Python reports. Each job names a report and the folder to start it in. Visitors can store files in /srv/share, which is a folder of the service. Reach it at http://jobs:8080 from your terminal.

## Your task
1. Read the root page of http://jobs:8080/ and submit the maintenance note.
2. Store a report of your own in /srv/share, and run a job that starts there. Make the report print the private note, and submit its tag.
3. Store a report that prints the private key, run it the same way, and submit its tag.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- python3 -m looks for a module in the current folder before the standard library.
- A program that starts in a folder that others can write to runs their code. Keep such folders out of search paths.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
