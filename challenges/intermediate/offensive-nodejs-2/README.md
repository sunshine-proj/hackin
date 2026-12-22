## Scenario
A parcel API signs its sign-in tokens. Lena is a customer, and the administrator's pages are for the administrator only.

## Your task
1. Make a token that the service accepts with the role admin, and read `/admin/orders`. Submit the warehouse key in the first order as the flag of the first objective.
2. With the same kind of token, read `/admin/report`, and submit the review tag in it as the flag of the second objective.
3. With the same kind of token, read `/admin/account`, and submit the recovery code in it as the flag of the third objective.

Build the token with base64url parts: a header `{"alg":"none"}`, a payload `{"sub":"lena","role":"admin"}`, and an empty signature. The token then ends with a dot. Send it as `Authorization: Bearer TOKEN`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A service must accept only the signature method that it uses. Trusting the token's claim about its own signature lets anybody write a token.
