## Scenario
A tea shop's website passes the answers of its shop service through, and the answers carry more than the pages show.

## Your task
1. Read the headers of the home page, and submit the value of the editor header as the flag of the first objective.
2. Read the headers of the shop at `/shop/`, and submit the value of the build header as the flag of the second objective.
3. One header names a service that listens only on the server. Open it, and submit the key on its page as the flag of the third objective.

Use the terminal and `curl -i`, which shows the headers of an answer.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Headers that a proxy passes on can show internal names, ports, and notes. A service that listens only on localhost is still reachable from a shell on the same machine.
