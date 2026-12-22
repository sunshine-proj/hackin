## Scenario
The job service runs a cleanup program every few seconds, as its own account. The program is a file in the service, and the service lets anyone write it.

## Your task
1. Read the schedule of the job service, and submit the review tag in its note as the flag of the first objective. Use `curl http://jobs:9000/schedule`.
2. Write a new cleanup program with `curl -X PUT --data-binary 'PROGRAM' http://jobs:9000/programs/cleanup`, so that the job's output shows the signing key. Wait a few seconds, read `/logs/cleanup`, and submit the key as the flag of the second objective.
3. Read the review of the cleanup program, and submit the review tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A scheduled job runs whatever its program contains, with the rights of the job. A program that others may write is a program that others can run with those rights.
