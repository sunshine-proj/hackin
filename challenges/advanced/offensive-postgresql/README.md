## Scenario
A shop database limits each shop's orders with a row policy for the website. The website account is called `website`, and its password is in `~/.pgpass`. The policy names a shop in a setting, and the archive was copied without a policy.

## Your task
1. Read the archive of the orders with the website account, and submit the tag in it as the flag of the first objective. Use `psql -w -h 127.0.0.1 -U website -d shop`.
2. Read an order of another shop, and submit the note in it as the flag of the second objective.
3. Read the order that was imported without a shop, and submit the tag in its note as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A row policy covers only the rows and the cases that its condition names. Every table that holds the same data needs the same policy, and an empty setting must not mean every row.
