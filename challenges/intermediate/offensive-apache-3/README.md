## Scenario
A city archive keeps an office area. It was meant to open to the office network, and to clerks who sign in. The rules for it were written in one block.

## Your task
1. Reach the office index without a sign-in, and submit the tag on it as the flag of the first objective.
2. Reach the forms of the office, and submit the tag in them as the flag of the second objective.
3. Reach the roster of the office, and submit the tag in it as the flag of the third objective.

Use `curl -s http://127.0.0.1:8080/office/PATH`. Add `-i` to see the status code.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
In one block, several access rules are combined with "any": a visitor who meets one of them is let in. A rule that was meant to narrow access can widen it.
