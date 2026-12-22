## Scenario
A parcel API answers with whole records. Customers see their own profile and orders, and staff fields come along with them.

## Your task
1. Sign in as lena, and submit the support code that the answer to the sign-in shows as the flag of the first objective.
2. Read your own profile, and submit the internal note in it as the flag of the second objective.
3. Read the order with the highest risk score, and submit the risk note in it as the flag of the third objective.

Use the terminal and `curl`. Sign in with `curl -s -X POST -H 'Content-Type: application/json' -d '{"name":"lena","password":"tea-garden-2026"}' http://127.0.0.1:8080/login`. The answer has a token, which you send as `-H "Authorization: Bearer TOKEN"`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
An answer that sends the whole record shows every field, including those that a customer should never see. Each answer should list the fields that it sends.
