## Scenario
A tea shop's website keeps a cache, so that pages load faster. An office member reads the account, messages, and security pages of the office account from time to time.

## Your task
1. Request `/account` with your own cookie, `Cookie: session=guest-1`, and submit the tag on the page as the flag of the first objective. Watch the header `X-Cache`.
2. Do the same for `/messages`, and submit the tag as the flag of the second objective.
3. Do the same for `/security`, and submit the tag as the flag of the third objective.

Use `curl -si -H 'Cookie: session=guest-1' http://127.0.0.1:8080/account`. If the answer is not what a guest should see, look at the cache.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A cache must separate the answers for each visitor. If its key leaves out the part that identifies the visitor, the cache hands one visitor's private page to another.
