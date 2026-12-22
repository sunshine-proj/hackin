## Scenario
A tea shop's proxy keeps its office area for the office network, which is `10.0.0.0/8`. The proxy has a rule that says which addresses are the office's, and it reads the client address from a header.

## Your task
1. Ask for `/office/` to see the refusal, then reach the office index, and submit its tag as the flag of the first objective.
2. Read the minutes of the office, and submit the tag in them as the flag of the second objective.
3. Read the keys of the shop, and submit the tag in them as the flag of the third objective.

Use `curl -s -H 'HEADER: VALUE' http://127.0.0.1:8080/office/PATH`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A proxy can only see the address that connects to it. If it trusts a header for the client's address, the client writes the address itself.
