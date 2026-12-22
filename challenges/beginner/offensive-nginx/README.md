## Scenario
A tea shop serves its website with nginx. Its folder holds more than the pages: the project was copied in with its history, an old draft, and a settings file.

## Your task
1. Find the project settings that the website was made from, and submit the deploy token in them as the flag of the first objective.
2. Find the old draft of the home page, and submit the reviewer note in it as the flag of the second objective.
3. Find the file with the mail settings, and submit the token in it as the flag of the third objective.

Use the terminal and `curl`, for example `curl -s http://127.0.0.1:8080/PATH`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A web server serves every file in its folder unless its configuration says otherwise. Hidden folders, backups, and settings files are not hidden from it.
