# Maintainer notes

## Solution

``` bash
curl -s 'http://LAB/departures/abc'
curl -s -X POST -d 'name=Robin&departure_id=1&seats=two' 'http://LAB/bookings'
curl -s 'http://LAB/staff/export?token=d44eedeba54aa240a1454917'
```

-   `release-tag`: `HACKIN{b67698315a12f383f9821962e6947169}`. Any value that
    is not a number in `/departures/<id>` raises `ValueError`. The debug page
    shows `RELEASE` in the settings and the footer.
-   `payment-key`: `HACKIN{df7856ff336b2ead66e53a87af5db989}`. The server does
    not check `seats`, so `int()` fails in `book()`. The local variables of
    that frame include `payment_key`, read from `payment.key`.
-   `staff-note`: `HACKIN{6afd1ad027ffe4011f04ce132abac45a}`. The source lines
    around the failing line in `departure()` show the route `/staff/export`
    and its token check. The settings table lists `EXPORT_TOKEN`. The export
    reads `staff_notes` from MySQL.

## Security note

The weakness is information disclosure through a debug error page, written
for this lab. It is not the Werkzeug interactive debugger, and it offers no way
to run code. A player gains at most the settings, the made-up database
password, the payment key, and the staff notes. The database is reachable only
by the web service, through the lab's internal network. All names, keys, and
passwords are made up. The sound version is `example-apps/booking-service`.
