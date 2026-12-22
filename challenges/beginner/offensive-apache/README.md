## Scenario
A city archive publishes articles and keeps an area for its office behind a sign-in. The server was set up with its default settings, and what it says in its answers and pages is more than a visitor needs.

## Your task
1. Read the server's configuration page, and submit the note that it lists as the flag of the first objective.
2. Ask for a page that does not exist, and submit the error reference of the answer as the flag of the second objective.
3. Ask for the office area without signing in, and submit the name of the area in the sign-in prompt as the flag of the third objective.

Use the terminal and `curl`. Add `-i` to see the headers of an answer.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A web server's pages and answers can describe its settings. A sign-in prompt can show more than a visitor should see.
