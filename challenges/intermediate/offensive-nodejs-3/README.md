## Scenario
A parcel API credits the payments that a payment provider reports. The provider signs each message. You are signed in as lena, and the vault opens at a balance of 100.

## Your task
1. Read the provider's last message at `/provider/last`, and send the same body and signature to `/payments` again. Submit the tag in the answer as the flag of the first objective. The header is `payment-signature: SIGNATURE`.
2. Repeat the message until your balance is at least 100 (see `/me`), then read `/vault` with `-H "Authorization: Bearer lena"`. Submit the vault key as the flag of the second objective.
3. Repeat the message until the balance is at least 500, and read `/vault/reserve`. Submit the reserve code as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A signature shows who sent a message. A server must also remember each message it has accepted, so that a message counts once.
