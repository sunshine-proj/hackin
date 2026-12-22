## Scenario
A parcel API has a new version with sign-in. The old app still uses the old version, which was never switched off and needs no sign-in.

## Your task
1. Read the orders of the old version, and submit the warehouse code in them as the flag of the first objective.
2. Read the user record of lena in the old version, and submit the reset code in it as the flag of the second objective.
3. Read the report of the old version, and submit the board copy note in it as the flag of the third objective.

Use the terminal and `curl`. The current version needs a sign-in, which the old one does not.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A service can keep old versions of its API running for years. Each version needs the same checks as the newest one.
