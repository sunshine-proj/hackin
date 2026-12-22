## Scenario
A city archive serves its public site and its staff intranet from one server. The intranet is not linked from the public pages, but the public home page has a comment about it.

## Your task
1. Reach the intranet by its host name, and submit the tag on its home page as the flag of the first objective.
2. Read the minutes of the board on the intranet, and submit the tag in them as the flag of the second objective.
3. Read the contacts in the files of the intranet, and submit the tag in them as the flag of the third objective.

Use `curl -s -H 'Host: NAME' http://127.0.0.1:8080/PATH`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A web server that hosts several sites picks one by the name that the visitor sends. An internal site with no sign-in is as open as the public one, if its name is known.
