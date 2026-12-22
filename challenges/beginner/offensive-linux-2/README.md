## Scenario
The sales office shares one shell account. Its settings file was written by a colleague, and the shell keeps a history of every command typed in it.

## Your task
1. Find the API token that the shell gives to its programs, and submit it as the flag of the first objective.
2. Find the token that was typed on a command line in an earlier session, and submit it as the flag of the second objective.
3. Find the shortcut for the sales login in the settings, and submit the token in it as the flag of the third objective.

Use the terminal. The commands `env`, `history`, and `alias` are a good start.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Environment variables, shell settings, and command history are readable by the account that uses them, and often by others who can read its files. A secret that is typed as an option of a command can end up in the history, and a shortcut can hide one too.
