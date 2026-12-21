from hackin_engine.logging import REDACTED, redact_sensitive


def test_sensitive_fields_are_redacted() -> None:
    event = {"event": "login", "db_password": "hunter2", "Flag": "x", "user": "ada"}
    event["output"] = "found HACKIN{abc} here"

    assert redact_sensitive(None, "info", event) == {
        "event": "login",
        "db_password": REDACTED,
        "Flag": REDACTED,
        "user": "ada",
        "output": f"found {REDACTED} here",
    }
