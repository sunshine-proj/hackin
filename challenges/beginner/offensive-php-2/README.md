## Scenario
A tea shop's order form sends its price, its customer level, and its discount in hidden fields of the form. The shop trusts them.

## Your task
1. Change the price that the form sends, and submit the reference that the answer gives as the flag of the first objective.
2. Change the level to a staff level, and submit the staff code of the answer as the flag of the second objective.
3. Send an order whose discount covers its whole total, and submit the free-order reference as the flag of the third objective.

Use the terminal and `curl -d`, for example `curl -s -d 'price=1&quantity=2&discount=0&level=customer' http://127.0.0.1:8080/order`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Hidden fields are sent by the visitor's own browser, so the visitor can change them. A server must take prices and discounts from its own catalog.
