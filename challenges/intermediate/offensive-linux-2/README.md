## Scenario
The office runs its reports in a job service. The service checks each job name against a rule before it opens the report. The service is run by its own account, which can read more than yours.

## Your task
1. Read the rules that the job service publishes, and submit the audit note in them as the flag of the first objective. Use `curl http://jobs:9000/rules`.
2. Find a job name that passes the rule but opens a file outside the reports, and submit the signing key in that file as the flag of the second objective.
3. With a job name of the same kind, open the notes for the administrator, and submit the flag in them as the flag of the third objective.

Use `curl -g "http://jobs:9000/run?job=NAME"`. The service is reached as `jobs`, and only this lab can reach it.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A rule that checks the start of a value can be passed with characters that the rest of the value uses to leave a folder. A service that runs with its own rights can then read what you cannot.
