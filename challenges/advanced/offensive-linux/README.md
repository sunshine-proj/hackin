## Scenario
The file server of a small office was used by an intruder for several days. The logs and the files that were left are all you have. Nobody has written up the incident yet.

## Your task
1. Find the first login that came from an address outside the office, and submit its evidence tag as the flag of the first objective. The logs are in `~/office/log/`.
2. Read the shell history of that session, and submit the evidence tag that closes it as the flag of the second objective.
3. Read the list of files that the intruder's script exported, and submit its evidence tag as the flag of the third objective.

## Scope
Attack nothing. This lab is about reading evidence. Do not scan or contact systems outside the lab.

## What you learn
An incident is reconstructed from its records: when access began, what was run, and what left the system. Each record must be read in its own context, and the times in the logs must be put in order.
