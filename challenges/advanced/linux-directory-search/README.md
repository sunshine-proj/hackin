## Scenario
You are a contractor who joined the office for one shift. The archive folder /srv/archive holds the handover of the last shift. The office keeps the folder closed to listing, so that others cannot see the names of its files.

## Your task
1. Read the welcome page in your home folder, and submit the tag in it.
2. Find the code of the shift in your home folder, and read the handover in /srv/archive by its name. Submit the tag in the handover.
3. The handover names the keys file. Read it, and submit the tag in it.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- Permissions are separate for listing, entering, and reading. A folder with execute permission but no read permission can be entered.
- A file in such a folder can be read by its name. Hidden names are not protected permissions.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
