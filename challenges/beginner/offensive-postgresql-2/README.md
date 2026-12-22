## Scenario
A shop database keeps the tables of its archive in one schema. The website signs in with its own role, and that role can read the whole schema.

## Your task
1. Find the coupon table of 2019, and submit the check code in it as the flag of the first objective.
2. Find the spring coupon table, and submit the check code in it as the flag of the second objective.
3. Find the old price list, and submit the check code in it as the flag of the third objective.

Use the terminal and `psql`. The website's password is in `~/.pgpass`, so `psql -h 127.0.0.1 -U website -d shop` needs no typing.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
The catalog lists every table that a role may read. A table that nobody uses any more is still a table, and it still shows its contents to anybody who can read it.
