## Scenario
A parcel API was set up with its debugging endpoints, which its developers used. They are still open to anybody who can reach the service.

## Your task
1. Find the debugging settings, and submit the payment key in them as the flag of the first objective.
2. Find the debugging log, and submit the sync token that a line of it records as the flag of the second objective.
3. Find the list of users that the debugging endpoints show, and submit the administrator's note as the flag of the third objective.

Use the terminal and `curl`, for example `curl -s http://127.0.0.1:8080/debug/config`.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
Debugging endpoints show what a developer needs, which is often much more than a visitor should see. They must be switched off before a service is used.
