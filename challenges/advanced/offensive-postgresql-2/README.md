## Scenario
A shop database limits the website's view of the orders to its own shop. A report view for the website was made by the owner of the table, and it lists the orders of every shop.

## Your task
1. Read the orders of shop two through the report view, `sales.order_list`, and submit the tag in the note as the flag of the first objective. The password of the website account is in `~/.pgpass`.
2. Read the orders of shop three through the same view, and submit the tag in the note as the flag of the second objective.
3. Read the description of the report view, and submit the review tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A view runs with the rights of its owner, unless it is set to run with the rights of the person who asks. A policy on the table does not follow the rows into a view of the table that its owner made.
