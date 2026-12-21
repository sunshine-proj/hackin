from typing import Literal

ErrorCode = Literal[
    "cancelled",
    "check_unavailable",
    "docker_error",
    "image_not_allowed",
    "image_unavailable",
    "no_subnet_available",
    "proxy_unavailable",
    "startup_timeout",
    "unhealthy",
]


class ProvisionError(Exception):
    """An instance could not be started. The code is safe to pass to the API."""

    def __init__(self, code: ErrorCode) -> None:
        super().__init__(code)
        self.code: ErrorCode = code
