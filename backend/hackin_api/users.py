"""Manage local accounts: python -m hackin_api.users {create,set-password} USERNAME"""

import argparse
import getpass
import re
import sys

from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session

from hackin_api.auth import hash_password
from hackin_api.config import Settings
from hackin_api.models import Role, User, UserSession

USERNAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
MIN_PASSWORD_LENGTH = 12
MAX_PASSWORD_LENGTH = 256


class AccountError(Exception):
    """The account could not be changed. The message is shown to the operator."""


def check_password(password: str) -> None:
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        raise AccountError(
            f"The password must have {MIN_PASSWORD_LENGTH} to {MAX_PASSWORD_LENGTH} characters."
        )


def create_user(
    database: Session, username: str, password: str, role: Role, commit: bool = True
) -> User:
    username = username.lower()
    if not USERNAME.fullmatch(username):
        raise AccountError("Usernames may have up to 32 letters, digits, hyphens, and underscores.")
    check_password(password)
    if database.scalar(select(User).where(User.username == username)):
        raise AccountError(f"User {username} already exists.")
    user = User(username=username, password_hash=hash_password(password), role=role)
    database.add(user)
    if commit:
        database.commit()
    else:
        database.flush()
    return user


def set_password(database: Session, username: str, password: str, commit: bool = True) -> None:
    """Change a password and sign the user out everywhere."""
    check_password(password)
    user = database.scalar(select(User).where(User.username == username.lower()))
    if user is None:
        raise AccountError(f"User {username} does not exist.")
    user.password_hash = hash_password(password)
    database.execute(delete(UserSession).where(UserSession.user_id == user.id))
    if commit:
        database.commit()


def read_password() -> str:
    if not sys.stdin.isatty():
        return sys.stdin.readline().rstrip("\n")
    password = getpass.getpass("Password: ")
    if getpass.getpass("Repeat password: ") != password:
        raise AccountError("The passwords do not match.")
    return password


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage local Hackin accounts.")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create", help="create an account")
    create.add_argument("username")
    create.add_argument("--admin", action="store_true", help="give the account the admin role")
    change = commands.add_parser("set-password", help="change a password and end its sessions")
    change.add_argument("username")
    arguments = parser.parse_args()

    engine = create_engine(Settings().database_url)
    try:
        password = read_password()
        with Session(engine) as database:
            if arguments.command == "create":
                role = Role.ADMIN if arguments.admin else Role.PLAYER
                create_user(database, arguments.username, password, role)
            else:
                set_password(database, arguments.username, password)
    except AccountError as error:
        print(error, file=sys.stderr)
        return 1
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
