## Scenario
A shop database keeps the accounts of its people. A person left the shop in June 2025, and nobody closed the account. The support desk left a handover note in the home folder.

## Your task
1. Read the handover note, find the account that is still in use, and read the weekly sales report with it. Submit the review code as the flag of the first objective. Use `psql -h 127.0.0.1 -U ACCOUNT -d shop`, with the password from the note in `PGPASSWORD`.
2. Read the support mailbox with the same account, and submit the refund code as the flag of the second objective.
3. Read the payroll with the same account, and submit the audit tag as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
An account of a person who has left is a way in. Closing an account when its owner leaves is part of the work, and so is reading the notes that name the accounts.
