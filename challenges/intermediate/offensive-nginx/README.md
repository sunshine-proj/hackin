## Scenario
A tea shop's website keeps a private folder that visitors must not reach. Its rules deny that folder by name, and a public folder is set up with an alias.

## Your task
1. Reach the weekly report in the private folder, and submit the tag in it as the flag of the first objective.
2. Reach the key notes in the private folder, and submit the tag in them as the flag of the second objective.
3. Reach the staff plan in the private folder, and submit the tag in it as the flag of the third objective.

Use `curl -s http://127.0.0.1:8080/PATH`. The address `/private/report.txt` is refused, and that is the rule working.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A location rule matches the start of a path. A path that begins with the same text, but goes on in another way, may not match it at all.
