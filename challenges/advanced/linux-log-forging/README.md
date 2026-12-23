## Scenario
The login audit records each attempt in its log. An administrator approves a review with an entry in the same log, and the review then releases the secrets of the service. Reach the audit service at http://audit:8080 from your terminal.

## Your task
1. Read the root page of http://audit:8080/ and submit the maintenance note.
2. Make the log contain an approval, then read the private note through the review, and submit its tag.
3. Read the private key through the review, and submit its tag.

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
- A log writer must refuse or escape line breaks in user input, or a visitor can write whole lines of its own.
- Check logs as untrusted data, and never let one line in a log decide an approval by itself.

The lab copies the rights of another account of the same lab, which is the
same kind of rights that a real service has. Real servers differ in their
details, so use the reasoning, not only the commands.
