## Scenario
A tea shop chooses its pages by a parameter. Each page is a file that the site includes. The shop keeps its secrets next to its pages, and its archive is kept outside the application.

## Your task
1. Make the page include the signing key, and submit the tag in it as the flag of the first objective. Use `curl -sg 'http://127.0.0.1:8080/?page=NAME'`.
2. Make the page include the staff note in the secrets folder, and submit the tag in it as the flag of the second objective.
3. Make the page include the archive outside the app, and submit the tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A page that takes a file name from a visitor must check the name. Otherwise the visitor can name any file that the server can read.
