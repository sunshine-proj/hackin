## Scenario
A tea shop is being set up, and its error messages are shown to visitors. The messages name the internal settings of the shop.

## Your task
1. Ask the report for a month that does not exist, and submit the report key in the error message as the flag of the first objective.
2. Use that key to open the staff page, and submit the staff note on it as the flag of the second objective.
3. Open the staff page with a wrong key, and submit the support reference in the error message as the flag of the third objective.

Use the terminal and `curl -g`, for example `curl -sg 'http://127.0.0.1:8080/report?month=13'`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Error messages that show visitors internal details help an attacker more than the visitor. Show a short message, and write the details to a log.
