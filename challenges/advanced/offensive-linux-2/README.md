## Scenario
After an intruder was removed from a file server, the office found changes to the account that the intruder had used. Each change may be a way back in. The changes are recorded in the copies of the account's files under `~/office`.

## Your task
1. Find the key that was added to the account for remote logins, and submit its evidence tag as the flag of the first objective.
2. Find the change to the shell's settings that runs a program when a shell starts, and submit its evidence tag as the flag of the second objective.
3. Find the job in the system schedule that runs the intruder's program every few minutes, and submit its evidence tag as the flag of the third objective.

## Scope
Attack nothing. This lab is about reading the traces of an intrusion. Do not scan or contact systems outside the lab.

## What you learn
An attacker who has access tries to keep it after the first door is closed. Keys, settings that run at start, and scheduled jobs are the usual places, and each needs its own removal.
