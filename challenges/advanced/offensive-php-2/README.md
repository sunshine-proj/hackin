## Scenario
A tea shop keeps its preferences in the cookie `prefs`. The site reads the cookie with PHP's `unserialize`, and it uses the objects it gets.

## Your task
1. Make a cookie `prefs` that holds a serialized `Prefs` object with `isAdmin` set to true. Use `prefs=$(printf 'O:5:"Prefs":1:{s:7:"isAdmin";b:1;}' | base64 -w0)`, and send it with `curl -s -H "Cookie: prefs=$prefs" http://127.0.0.1:8080/home`. Submit the tag as the flag of the first objective.
2. Make a `Vault` object with `open` set to true, and read `/vault`. Submit the tag as the flag of the second objective.
3. Make an `Archive` object whose `folder` is `/srv/data/archive-private`, and read `/archive`. Submit the tag in the index as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Turning data into objects must never trust the data. An object that the visitor can write may change what the application does, with the rights of the application.
