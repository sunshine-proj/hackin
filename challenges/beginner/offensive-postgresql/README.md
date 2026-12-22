## Scenario
A shop database serves several shops. Its support desk signs in with its own role, and the server's rules let that role in without a password.

## Your task
1. Sign in as the support role without a password, and submit the vendor code in the staff notes as the flag of the first objective.
2. Read the refunds of the sales schema with the same role, and submit the case code of the broken teapot as the flag of the second objective.
3. Read the customers, and submit the loyalty code of the first customer as the flag of the third objective.

Use the terminal and `psql`, for example `psql -w -h 127.0.0.1 -U support -d shop`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Sign-in rules say who may connect and whether a password is needed. A rule that says `trust` lets anybody with network access to the database connect as that role.
