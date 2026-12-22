## Scenario
A tea shop's proxy serves its reports. A report service runs in the same server, and an internal statistics service runs beside it, which only the office should reach.

## Your task
1. Make the proxy reach the internal statistics service, and submit the tag on its front page as the flag of the first objective. Use `curl -s -H 'X-Report-Host: ADDRESS' http://127.0.0.1:8080/reports/`.
2. Make the proxy reach the orders page of that service, and submit the tag on it as the flag of the second objective.
3. Make the proxy reach the keys page of that service, and submit the tag on it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A proxy that chooses its target from a request is a way to reach what it can reach. Each target must be fixed by the server, not by the visitor.
