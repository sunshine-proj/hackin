## Scenario
A tea shop's staff area is behind a session cookie. The shop's developer built the cookie from the clock, and the staff area accepts the cookies of the current minute and of the minute before.

## Your task
1. Make a session cookie that the staff area accepts, and submit the tag on the staff home page as the flag of the first objective. The cookie is named `session`. Compute it as `md5` of `MINUTE|staff`, where `MINUTE` is the time in seconds divided by 60, rounded down: `t=$(printf '%s' "$(( $(date +%s) / 60 ))|staff" | md5sum | cut -d' ' -f1)`.
2. With the same cookie, read the payroll, and submit the tag on it as the flag of the second objective.
3. With the same cookie, read the keys of the shop, and submit the tag on them as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A session token must be random and secret. A token that is a guessable function of the time is no protection, because anybody who knows the function can make it.
