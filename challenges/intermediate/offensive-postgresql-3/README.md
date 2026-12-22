## Scenario
A shop database keeps each department's tables in its own schema. The marketing account signs in with its password, which is in `~/.pgpass`, and the accounting tables were shared with it by mistake.

## Your task
1. Read the accounting budget with the marketing account, and submit the code in it as the flag of the first objective. Use `psql -w -h 127.0.0.1 -U marketing -d shop`.
2. Read the accounting invoices, and submit the audit tag in them as the flag of the second objective.
3. Read the accounting salaries, and submit the review file in them as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A grant on a whole schema covers every table in it, including those of other departments. Grants should name the tables that a role needs.
