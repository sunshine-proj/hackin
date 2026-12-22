## Scenario
A parcel API lets customers sign in, export their data, and reset their passwords. The administrator's pages are behind a sign-in as the administrator. You are signed in as lena, with the password `tea-garden-2026`.

## Your task
1. Read the export of the administrator's account with your sign-in, and submit the export note in it as the flag of the first objective.
2. Use the reset token that the export shows, reset the administrator's password, sign in as the administrator, and read `/admin/report`. Submit the tag as the flag of the second objective.
3. With the administrator's sign-in, read `/admin/audit`, and submit the tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A security problem is often a chain. An export that is too generous, a reset that trusts a token without its owner, and a sign-in that is not checked again each add a step. Each step needs its own fix.
