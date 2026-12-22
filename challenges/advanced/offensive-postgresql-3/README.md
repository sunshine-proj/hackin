## Scenario
A shop database has a lookup function for the website. The function runs with the rights of its owner, and it builds its query by joining the item that the caller sends.

## Your task
1. Make the lookup read the ledger, and submit the code in it as the flag of the first objective. Use `psql -w -h 127.0.0.1 -U website -d shop -At -c "SELECT * FROM sales.find_order('x')"`, and join a quote and a UNION to the item.
2. Make the lookup read the staff notes, and submit the tag in them as the flag of the second objective.
3. Read the comment of the lookup function, and submit the review tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A query that is built by joining the caller's text can be changed by the caller. A function that runs with its owner's rights makes such a change reach everything its owner can read.
