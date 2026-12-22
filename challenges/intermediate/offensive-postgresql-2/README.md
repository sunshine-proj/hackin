## Scenario
A shop database keeps its customers' notes and cards in a table that only the owner may read. The website may still look up a customer with a function that the owner wrote for it.

## Your task
1. Look up the first customer, and submit the loyalty code in the note as the flag of the first objective. Use `psql -w -h 127.0.0.1 -U website -d shop -c "SELECT * FROM sales.customer_name(1)"`. The password is in `~/.pgpass`.
2. Look up the VIP account, and submit the review tag in its note as the flag of the second objective.
3. Read the comment of the lookup function, and submit the review tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A function that runs with its owner's rights can read what its caller cannot. Such a function must check the caller, and must not return more than its job needs.
