## Scenario
A parcel API sells tea for 60 from a balance of 100. The demo account can be topped up with `POST /refill`. The purchases read the balance, wait for the payment provider, and then write the new balance. You are signed in as lena, with the password `tea-garden-2026`.

## Your task
1. Make two purchases at the same time, each of 60. Submit the overdraft code in an answer as the flag of the first objective.
2. Send six purchases at the same time, so that the total of your purchases is above 300, and read `/giftcard`. Submit the gift card code as the flag of the second objective.
3. Read `/ledger`, and submit the audit tag in it as the flag of the third objective.

Each objective can start from a fresh balance: `curl -s -X POST -H "Authorization: Bearer $T" http://127.0.0.1:8080/refill`. Sign in with `curl -s -X POST -H 'Content-Type: application/json' -d '{"name":"lena","password":"tea-garden-2026"}' http://127.0.0.1:8080/login`, and send the token as `Authorization: Bearer TOKEN`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A check and the write that follows it must be one step. When they are separated by a wait, requests that come in together all pass the check before any of them writes.
