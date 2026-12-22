## Scenario
A tea shop keeps its vault behind a three digit code. The code opens the vault for the visitor who sends it, and the vault holds its index and the roster of its keys.

## Your task
1. Find the three digit code that opens the vault, and submit the tag that the answer shows as the flag of the first objective.
2. Open the vault with the cookie that the unlock answer sets, and submit the tag in the index as the flag of the second objective.
3. With the same cookie, read the roster of the keys, and submit the tag in it as the flag of the third objective.

Use `curl -s http://127.0.0.1:8080/unlock?code=NNN`. Keep the cookie with `curl -c jar` and `curl -b jar`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A short secret that can be tried many times is no secret. A server must limit the wrong attempts, for example by address and by time.
