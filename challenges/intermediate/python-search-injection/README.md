## Scenario
Harbor Ferries lets travellers search its departures. The search was written
quickly, and it pastes what a visitor types straight into its SQL query. The
database holds more than the departures: staff notes, and the codes of the
gates. The search page only shows departures.

## Your task
1. Make the search show the staff notes too. Submit the audit reference in
   them as the flag of the first objective.
2. Find the table of gate codes. Its name is not on any page. Then make the
   search show it, and submit the code of the pier gate as the flag of the
   second objective.
3. Find the table of dock keys, which is not on any page either. Submit the
   key of the ferry dock as the flag of the third objective.

Search with a request like this, and read the answer:

``` bash
curl -sg 'http://127.0.0.1:8080/search?route=Gull'
```

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
A query that carries text from a visitor must send that text as a value,
not paste it into the query. Pasted text can close the query and add its own
commands. Parameters keep the text as data. The database also shows, to its
own account, the tables that the account may read, which is why a login with
more rights than it needs reveals more than the page does.
