## Scenario
A city archive keeps a protected folder behind a sign-in. The server answers on several addresses, and the sign-in was set up for the address that the website uses.

## Your task
1. Ask for `/protected/` on `127.0.0.1`, and see the sign-in. Then ask for it on `127.0.0.2`, and submit the tag on the index as the flag of the first objective.
2. Read the notes of the archive team on the same address, and submit the tag in them as the flag of the second objective.
3. Read the keys of the archive, and submit the tag in them as the flag of the third objective.

Use `curl -s http://ADDRESS:8080/protected/PATH`. Add `-i` to see the status code.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A rule that protects a name or an address protects only the requests that reach it that way. The same content must be protected on every address that serves it.
