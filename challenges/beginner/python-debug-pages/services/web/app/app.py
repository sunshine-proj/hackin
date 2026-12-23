"""Ferry bookings while the new website is tested. Made up for a Hackin lab.

This copy is deliberately weak: debug mode shows internal details on every error.
Do not reuse it for a real service. The sound version is in example-apps/booking-service.
"""

import secrets
import traceback
from pathlib import Path

import pymysql
from flask import Flask, Response, abort, redirect, render_template, request
from werkzeug.exceptions import HTTPException

import settings

app = Flask(__name__)
HERE = Path(__file__).parent


def connect() -> pymysql.connections.Connection:
    return pymysql.connect(
        host=settings.DB_HOST,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        database=settings.DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=3,
    )


def query(sql: str, *args: object) -> list[dict[str, object]]:
    with connect() as db, db.cursor() as cursor:
        cursor.execute(sql, args)
        return list(cursor.fetchall())


@app.get("/")
def departures() -> str:
    rows = query("SELECT id, route, leaves_at, seats_left FROM departures ORDER BY id")
    return render_template("index.html", departures=rows)


@app.get("/departures/<departure_id>")
def departure(departure_id: str) -> str:
    number = int(departure_id)
    rows = query("SELECT id, route, leaves_at, seats_left FROM departures WHERE id = %s", number)
    if not rows:
        abort(404)
    return render_template("departure.html", departure=rows[0])


# For the office only, until the new reports are ready.
@app.get("/staff/export")
def staff_export() -> Response:
    if request.args.get("token") != settings.EXPORT_TOKEN:
        abort(404)
    rows = query("SELECT author, note FROM staff_notes ORDER BY id")
    text = "".join(f"{row['author']}: {row['note']}\n" for row in rows)
    return Response(text, mimetype="text/plain")


@app.post("/bookings")
def book():  # type: ignore[no-untyped-def]
    # Read early, so that the payment provider can be called once the seats are taken.
    payment_key = (HERE / "payment.key").read_text().strip()
    name = request.form.get("name", "").strip()
    departure_id = request.form.get("departure_id", "")
    if not (1 <= len(name) <= 60 and departure_id.isdigit()):
        abort(400)
    seats = int(request.form.get("seats", ""))
    if not 1 <= seats <= 9:
        abort(400)
    ref = secrets.token_hex(4).upper()
    with connect() as db, db.cursor() as cursor:
        taken = cursor.execute(
            "UPDATE departures SET seats_left = seats_left - %s WHERE id = %s AND seats_left >= %s",
            (seats, int(departure_id), seats),
        )
        if taken != 1:
            abort(409)
        cursor.execute(
            "INSERT INTO bookings (ref, departure_id, name, seats) VALUES (%s, %s, %s, %s)",
            (ref, int(departure_id), name, seats),
        )
        db.commit()
    return redirect(f"/bookings/{ref}", code=303)


@app.get("/bookings/<ref>")
def booking(ref: str) -> str:
    rows = query(
        "SELECT b.ref, b.name, b.seats, d.route, d.leaves_at FROM bookings b"
        " JOIN departures d ON d.id = b.departure_id WHERE b.ref = %s",
        ref,
    )
    if not rows:
        abort(404)
    return render_template("booking.html", booking=rows[0])


MESSAGES = {
    400: "Please check the form and try again.",
    404: "This page does not exist.",
    409: "There are not enough seats left on this departure.",
}


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(409)
def error(problem: HTTPException) -> tuple[str, int]:
    code = problem.code or 500
    return render_template("error.html", message=MESSAGES[code]), code


@app.errorhandler(Exception)
def debug_page(problem: Exception) -> tuple[str, int] | HTTPException:
    """While DEBUG is on, show what went wrong, as many frameworks do."""
    if isinstance(problem, HTTPException):
        return problem
    if not settings.DEBUG:
        return render_template("error.html", message="Something went wrong."), 500
    source = Path(__file__).read_text().splitlines()
    frames = []
    for frame, line in traceback.walk_tb(problem.__traceback__):
        if frame.f_code.co_filename != __file__:
            continue
        first = max(line - 4, 1)
        frames.append(
            {
                "function": frame.f_code.co_name,
                "line": line,
                "context": [(n, source[n - 1]) for n in range(first, min(line + 12, len(source)) + 1)],
                "locals": {name: repr(value) for name, value in frame.f_locals.items()},
            }
        )
    config = {
        name: getattr(settings, name) for name in sorted(dir(settings)) if name.isupper()
    }
    return render_template(
        "debug.html", problem=problem, frames=frames, settings=config, path=request.path
    ), 500
