## Scenario
A city archive's members area is behind HTTPS on port 8443. The members sign in with a client certificate. The check accepts any certificate that is sent.

## Your task
1. Make a certificate of your own: `openssl req -x509 -newkey rsa:2048 -nodes -keyout me.key -out me.crt -days 1 -subj /CN=me`. Request `https://127.0.0.1:8443/members/` with `curl -k --cert me.crt --key me.key`, and submit the tag on the index as the flag of the first objective.
2. With the same certificate, read the minutes of the members, and submit the tag in them as the flag of the second objective.
3. With the same certificate, read the keys of the members, and submit the tag in them as the flag of the third objective.

Without a certificate, the members area refuses you.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A client certificate proves who holds it only if a trusted authority signed it. A check that asks only whether a certificate was sent accepts anybody who can make one.
