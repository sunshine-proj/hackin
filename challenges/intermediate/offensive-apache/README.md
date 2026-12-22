## Scenario
A city archive keeps an office area behind a sign-in. The website was reorganised, and an older name for the same folder was kept for the staff's bookmarks.

## Your task
1. Ask for `/office/` and see the sign-in. Then reach the same folder under its older name, and submit the tag on the staff page as the flag of the first objective.
2. Read the payroll under the same name, and submit the tag in it as the flag of the second objective.
3. Read the roster of the office, and submit the tag in it as the flag of the third objective.

Use `curl -s http://127.0.0.1:8080/PATH`. Add `-i` to see the status code.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A sign-in covers the address that it names. The same files can be reached under another address, and the sign-in must cover that address too.
