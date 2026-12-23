"""Ferry departures with a search. Made up for a Hackin lab.

This copy is deliberately weak: the search builds its SQL from the visitor's
text. Do not reuse it for a real service. The sound version is in
example-apps/booking-service.
"""

import os

import pymysql
from flask import Flask, abort, render_template, request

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


@app.get("/search")
def search() -> str:
    term = request.args.get("route", "")
    # The term goes into the pattern as it is, so that partial names work with LIKE.
    sql = f"SELECT id, route, leaves_at, seats_left FROM departures WHERE route LIKE '%{term}%' ORDER BY id"
    with connect() as db, db.cursor() as cursor:
        cursor.execute(sql)
        rows = list(cursor.fetchall())
    return render_template("search.html", term=term, rows=rows)


MESSAGES = {404: "This page does not exist."}


@app.errorhandler(404)
def not_found(problem: Exception) -> tuple[str, int]:
    return render_template("error.html", message=MESSAGES[404]), 404
