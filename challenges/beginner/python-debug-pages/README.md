## Scenario
Harbor Ferries is testing its new booking website, written in Python with a
MySQL database. The developers left debug mode on, so that they can see what
goes wrong. Everybody else can see it too.

## Your task
1. Make a page of the website fail. Submit the release tag that the error page
   shows.
2. Make a booking fail. The error page shows the values that the booking code
   was working with. Submit the payment key among them.
3. The error pages also show parts of the source code and the settings. Use
   them to open a page for the office, and submit the audit reference in its
   notes.

The website is the link on this page. You can use a browser, or curl:

``` bash
curl -s 'http://LAB-ADDRESS/departures/1'
curl -s -X POST -d 'name=Robin&departure_id=1&seats=1' 'http://LAB-ADDRESS/bookings'
```

## Scope
Attack only this lab. Do not scan or contact systems outside the lab.

## What you learn
An error page for developers explains the error with everything around it:
source code, values, and settings. On a public website, that is a map for an
attacker. Switch debug mode off, show visitors a short message, and write the
details to a log that only the team can read. Check input on the server, even
when the form checks it in the browser.
