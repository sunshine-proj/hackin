## Scenario
A tea shop's reports are made from the name of a class that the visitor sends. The shop lists the names of its reports for the staff.

## Your task
1. Read the list of report names at `/reports`. Make the shop render the staff report with `curl -s 'http://127.0.0.1:8080/report?class=StaffReport'`, and submit the tag in it as the flag of the first objective.
2. Render the backup report, and submit the tag in it as the flag of the second objective.
3. Render the audit report, and submit the tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A name that comes from a visitor must be checked against a list of allowed names. Making an object from the visitor's name lets the visitor pick every class of the application.
