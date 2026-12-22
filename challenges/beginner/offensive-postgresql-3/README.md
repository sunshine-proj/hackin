## Scenario
A shop's website signs in with its own role. The role was given a second role, for reports, so that the reports would work. The website does not need the accounting tables.

## Your task
1. Sign in as the website role, find the roles that it belongs to, and submit the code in the budget as the flag of the first objective.
2. Read the salaries with the same rights, and submit the review file reference as the flag of the second objective.
3. Read the invoices with the same rights, and submit the audit tag of the first invoice as the flag of the third objective.

Use the terminal and `psql`. The website's password is in `~/.pgpass`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A role inherits the rights of the roles that it belongs to. Rights that a role does not need should be taken away, and the roles that it belongs to should be checked too.
