## Scenario
A city archive keeps its drafts in a folder behind a sign-in. Its press pages are shown under a public address, `/press/`, and the rules for that address rewrite the request to the drafts.

## Your task
1. Ask for `/protected/` and see the sign-in. Then ask for the press drafts under `/press/`, and submit the tag on their index as the flag of the first objective.
2. Read the press release draft under `/press/`, and submit the tag in it as the flag of the second objective.
3. Read the embargoed notes under `/press/`, and submit the tag in them as the flag of the third objective.

Use `curl -s http://127.0.0.1:8080/press/PATH`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A rewrite rule can send a request to a place that a rule does not guard. Access rules must be checked on the address that the file is really served from, and on every address that leads to it.
