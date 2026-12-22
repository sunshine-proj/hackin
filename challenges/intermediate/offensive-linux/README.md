## Scenario
A small office keeps copies of its group and rule files for an audit. Your account was set up in a hurry, and the audit has not been finished.

## Your task
1. Read the copy of the group file in `~/office/etc`, and submit the review tag at its end as the flag of the first objective.
2. Find the ledger that a group of yours may read, and submit the tag in it as the flag of the second objective. Use `id` and `ls -l`.
3. Read the copy of the sudoers rules, find the rule for `clerks` that gives more than the work needs, and submit the review tag in it as the flag of the third objective.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab. The files are copies, and changing them does not change any real system.

## What you learn
A group can be a source of rights that nobody meant to give. Your primary group decides which files you may read, even when it was not chosen for you.
