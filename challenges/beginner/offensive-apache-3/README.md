## Scenario
A city archive keeps its office area behind a sign-in. The rules for the area were written for one kind of request only.

## Your task
1. Send a POST request for the office duty roster without signing in, and submit the key on it as the flag of the first objective.
2. Send a POST request for the payroll file, and submit the key in it as the flag of the second objective.
3. Send an OPTIONS request to the office folder, and submit the note in its headers as the flag of the third objective.

Use the terminal and `curl`. For example, `curl -X POST URL`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A rule that checks only some HTTP methods leaves the others open. Each method needs its own rule, or the rule should allow only the methods that the site needs.
