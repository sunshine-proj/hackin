## Scenario
A tea shop repeats what visitors type in its search and its comments. Its moderators were given notes that show when a text contains markup, and the notes are still shown.

## Your task
1. Search for text with an HTML tag in it, and submit the moderator note on the search page as the flag of the first objective.
2. Post a comment with a picture tag in it, and submit the moderator note on the comments page as the flag of the second objective.
3. Search for text with a double quote in it, and submit the moderator note on the search page as the flag of the third objective.

Use the terminal and `curl`. The search is `curl -G --data-urlencode 'search=TEXT' http://127.0.0.1:8080/`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A page that writes visitor text back without escaping it lets the visitor change the page. Escaping must happen where the text goes into the HTML.
