## Scenario
A tea shop has a public website, and its next version is prepared on a test name of the same server. The test version was meant for the office only.

## Your task
1. Find the name of the test website, and submit the token on its home page as the flag of the first objective.
2. Find the draft notes of the test website, and submit the account token in them as the flag of the second objective.
3. Find the staff area of the test website, and submit the key in its shift plan as the flag of the third objective.

Use the terminal and `curl`. A name is sent with `curl -H "Host: NAME" http://127.0.0.1:8080/PATH`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
One server can host several websites that it tells apart by their names. A test website that is not protected is as open as the public one.
