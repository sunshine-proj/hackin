## Scenario
A parcel API has sign-in for customers. Its lookups take a number and return the record with that number. You are signed in as lena, with the password `tea-garden-2026`.

## Your task
1. Look up an order of another customer, and submit the customs code in its note as the flag of the first objective.
2. Look up the profile of the board member, and submit the board pass in its private note as the flag of the second objective.
3. Look up an invoice of another customer, and submit the audit tag in its note as the flag of the third objective.

Sign in with `curl -s -X POST -H 'Content-Type: application/json' -d '{"name":"lena","password":"tea-garden-2026"}' http://127.0.0.1:8080/login`. Send the token as `-H "Authorization: Bearer TOKEN"`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A signed-in user must be the owner of a record before the record is returned. Finding a record by its number is not a check of who may see it.
