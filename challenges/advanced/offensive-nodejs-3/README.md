## Scenario
A parcel API keeps the customer's basket in the cookie `basket`. The cookie has three parts. Only the first part is signed, and the service trusts the others.

## Your task
1. Add a teapot to the basket, then rewrite the last part of the cookie so that the total is 1. Check out, and submit the reference of the price check as the flag of the first objective.
2. Set the vip flag in the last part to true, and read `/vault`. Submit the vault key as the flag of the second objective.
3. Set the coupon in the last part to `STAFF`, check out, and submit the staff code as the flag of the third objective.

Sign in as `lena` with `Authorization: Bearer lena`. The parts are `ITEMS.SIGNATURE.REST`, where REST is the base64url of `{"total","coupon","vip"}`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A signature that covers only some of a value protects only those parts. Everything else in the same cookie is a value that the client may write.
