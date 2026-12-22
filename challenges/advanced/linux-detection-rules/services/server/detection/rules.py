"""Reads the rules of ~/rules.toml, and finds the records that they raise alarms for."""

import json
import re
import tomllib
from pathlib import Path

RULES = Path("/home/player/rules.toml")
KEYS = {"description", "match", "except"}


class RuleError(Exception):
    pass


def tables(rule: str, key: str, value: object) -> list[dict[str, re.Pattern[str]]]:
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, list) or not all(isinstance(table, dict) for table in value):
        raise RuleError(f"{rule}: {key} must be a table or a list of tables")
    compiled = []
    for table in value:
        patterns = {}
        for field, pattern in table.items():
            if not isinstance(pattern, str):
                raise RuleError(f"{rule}: the value of {field} must be a text in quotes")
            try:
                patterns[field] = re.compile(pattern)
            except re.error as error:
                raise RuleError(f"{rule}: {field}: {error}") from None
        compiled.append(patterns)
    return compiled


def load() -> dict[str, tuple[list, list]]:
    try:
        data = tomllib.loads(RULES.read_text())
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise RuleError(f"{RULES}: {error}") from None
    rules = {}
    for name, rule in data.items():
        if not isinstance(rule, dict) or not set(rule) <= KEYS or "match" not in rule:
            raise RuleError(f"{name}: a rule has match, and may have except and description")
        rules[name] = (tables(name, "match", rule["match"]), tables(name, "except", rule.get("except", [])))
    return rules


def fits(record: dict, table: dict[str, re.Pattern[str]]) -> bool:
    return all(pattern.search(str(record.get(field, ""))) for field, pattern in table.items())


def alarms(rule: tuple[list, list], record: dict) -> bool:
    matches, exceptions = rule
    return any(fits(record, table) for table in matches) and not any(fits(record, table) for table in exceptions)


def read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
