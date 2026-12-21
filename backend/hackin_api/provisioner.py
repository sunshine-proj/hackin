"""Client for the provisioning service."""

import httpx

from hackin_api.health import CHECK_TIMEOUT_SECONDS

# Starting may include downloading or building images.
START_TIMEOUT_SECONDS = 900
REMOVE_TIMEOUT_SECONDS = 120
QUERY_TIMEOUT_SECONDS = 20


class StartError(Exception):
    """The lab could not be started. The code is a short, safe identifier."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class CheckError(Exception):
    """The lab could not be checked, so nothing is known about the objective."""


class Provisioner:
    def __init__(self, base_url: str, transport: httpx.BaseTransport | None = None) -> None:
        self._client = httpx.Client(base_url=base_url, transport=transport)

    def check_health(self) -> None:
        self._client.get("/health", timeout=CHECK_TIMEOUT_SECONDS).raise_for_status()

    def start(self, instance_id: str, challenge_id: str) -> None:
        """Create or recreate a lab, returning when it is ready."""
        try:
            response = self._client.put(
                f"/instances/{instance_id}",
                json={"challenge_id": challenge_id},
                timeout=START_TIMEOUT_SECONDS,
            )
        except httpx.HTTPError as error:
            raise StartError("provisioner_unavailable") from error
        if response.status_code in (404, 409):
            raise StartError(str(response.json()["detail"])[:64])
        if response.is_error:
            raise StartError("provisioner_error")

    def remove(self, instance_id: str) -> None:
        """Remove a lab. Raises httpx.HTTPError if it may still exist."""
        self._client.delete(
            f"/instances/{instance_id}", timeout=REMOVE_TIMEOUT_SECONDS
        ).raise_for_status()

    def reconcile(self) -> dict[str, bool]:
        """Return the labs that exist, and whether each still works."""
        response = self._client.post("/reconcile", timeout=REMOVE_TIMEOUT_SECONDS)
        labs: dict[str, bool] = response.raise_for_status().json()
        return labs

    def run_check(self, instance_id: str, objective_id: str) -> bool:
        """Return whether a running lab meets an objective."""
        path = f"/instances/{instance_id}/checks/{objective_id}"
        try:
            response = self._client.post(path, timeout=QUERY_TIMEOUT_SECONDS).raise_for_status()
        except httpx.HTTPError as error:
            raise CheckError from error
        return response.json() is True

    def read_logs(self, instance_id: str) -> dict[str, str]:
        """Return the last output of each service of a lab."""
        response = self._client.get(f"/instances/{instance_id}/logs", timeout=QUERY_TIMEOUT_SECONDS)
        logs: dict[str, str] = response.raise_for_status().json()
        return logs

    def close(self) -> None:
        self._client.close()
