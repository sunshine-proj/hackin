## Scenario
The file server of a small office runs a few helper programs in the background. Nobody has looked at them since they were started.

## Your task
1. Find the sync token that a helper program was started with, and submit it as the flag of the first objective.
2. Find the web server that runs only on the server itself. Read its status page, and submit the debug note on that page as the flag of the second objective.
3. On the same web server, find the sync log in its folders, and submit the flag in it as the flag of the third objective.

Use the terminal. Commands such as `ps aux` and `curl` are a good start.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Every user on a system can usually list the running programs and their command lines. A web server that listens only on localhost is not reachable from outside, but anybody with a shell on the machine can use it, and a server that lists folders shows everything in them.
