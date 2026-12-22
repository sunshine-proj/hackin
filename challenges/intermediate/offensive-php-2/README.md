## Scenario
A tea shop's members area signs its members in. The clerks of the office sign in from links that the shop sends them, and the session keeps whatever id the link carried.

## Your task
1. Choose an id, such as `fixation-sid-0123456789abcdef`. Send it to the office with `curl -s -d 'sid=ID' http://127.0.0.1:8080/share`. Wait about five seconds, then read `/members` with `curl -s -b 'PHPSESSID=ID' http://127.0.0.1:8080/members`. Submit the tag as the flag of the first objective.
2. With the same id, read `/members/profile`, and submit the note in it as the flag of the second objective.
3. With the same id, read `/members/keys`, and submit the tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A session id must change when a visitor signs in. If it does not, an id that the attacker chose before the sign-in becomes a signed-in session.
