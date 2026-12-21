## Solution
For `postgres-recon`, `postgres-evidence`, and `postgres-report`, use `psql -U postgres` for read-only inspection, then touch the three lab state files.

## Security note
The database uses a lab-only password and has no external route.
