"""Ferry bookings: a small, made-up example application. Do not reuse it for a real service."""

import os
import secrets

import pymysql
from flask import Flask, abort, redirect, render_template, request

app = Flask(__name__)


def connect() -> pymysql.connections.Connection:
    return pymysql.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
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


@app.get("/departures/<int:departure_id>")
def departure(departure_id: int) -> str:
    rows = query("SELECT id, route, leaves_at, seats_left FROM departures WHERE id = %s", departure_id)
    if not rows:
        abort(404)
    return render_template("departure.html", departure=rows[0])


@app.post("/bookings")
def book():  # type: ignore[no-untyped-def]
    name = request.form.get("name", "").strip()
    departure_id = request.form.get("departure_id", "")
    seats = request.form.get("seats", "")
    if not (1 <= len(name) <= 60 and departure_id.isdigit() and seats.isdigit()):
        abort(400)
    if not 1 <= int(seats) <= 9:
        abort(400)
    ref = secrets.token_hex(4).upper()
    with connect() as db, db.cursor() as cursor:
        taken = cursor.execute(
            "UPDATE departures SET seats_left = seats_left - %s WHERE id = %s AND seats_left >= %s",
            (int(seats), int(departure_id), int(seats)),
        )
        if taken != 1:
            abort(409)
        cursor.execute(
            "INSERT INTO bookings (ref, departure_id, name, seats) VALUES (%s, %s, %s, %s)",
            (ref, int(departure_id), name, int(seats)),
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
    500: "Something went wrong. Please try again later.",
}


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(500)
def error(problem: Exception) -> tuple[str, int]:
    code = getattr(problem, "code", 500)
    return render_template("error.html", message=MESSAGES[code]), code
