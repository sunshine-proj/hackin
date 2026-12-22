## Scenario
A file server shows a program running from a temporary folder, under the account of a clerk. The office rule says that no program runs from there. Recorded evidence was collected before the server was restarted.

## Your task
1. Find the line of the process list that names the program, and submit the tag in its command line as the flag of the first objective.
2. Find the outbound connection of that process, and submit its tag as the flag of the second objective.
3. Find the file check of the program, and submit the ticket tag in it as the flag of the third objective.

The evidence is in `~/office/evidence/`. Read the rules there too.

## Scope
Attack nothing. This lab is about explaining a process from its evidence. Do not scan or contact systems outside the lab.

## What you learn
A process is explained by what it runs, who started it, where it came from, and where it talks to. An explanation must be based on the records, and it must say what is still unknown.
