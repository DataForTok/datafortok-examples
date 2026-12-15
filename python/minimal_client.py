"""A small, dependency-light client for the DataForTok API (https://datafortok.com/docs).

It does three things the examples need:
  1. POST a job with ?wait=true, so most calls return the finished job in one response.
  2. If the job is still running after the wait (HTTP 202), poll GET /v1/jobs/{id} until it ends.
  3. Turn API errors into one exception that carries the API's error code.

Every job call sends an Idempotency-Key, so a retry after a timeout or a 429 never creates
(or pays for) a second job. Only `requests` is required.

The official client is the `datafortok` package (Python 3.11+, see official_client.py and
https://datafortok.com/docs/python-client); this file is the no-install alternative.
"""

from __future__ import annotations

import os
import time
import uuid
from typing import Any, NoReturn

import requests

API_BASE = os.environ.get("DATAFORTOK_BASE_URL", "https://api.datafortok.com")
MAX_SYNC_WAIT_SECONDS = 60  # the API's longest ?wait=true


class DataForTokError(Exception):
    """A request the API refused (4xx/5xx) or a job that failed."""

    def __init__(self, status: int | None, code: str, message: str, details: Any = None):
        super().__init__(f"{code}: {message}")
        self.status = status
        self.code = code
        self.details = details


def _api_key() -> str:
    key = os.environ.get("DATAFORTOK_API_KEY")
    if not key:
        raise SystemExit(
            "Set DATAFORTOK_API_KEY first. Get a key at https://datafortok.com/dashboard/keys "
            "(sk_test_... keys are free and return sample data)."
        )
    return key


def _raise_for_error(response: requests.Response) -> NoReturn:
    try:
        error = response.json().get("error", {})
    except ValueError:
        error = {}
    raise DataForTokError(
        response.status_code,
        error.get("code", f"http_{response.status_code}"),
        error.get("message", response.text[:200]),
        error.get("details"),
    )


class DataForTok:
    def __init__(self, api_key: str | None = None, base_url: str = API_BASE):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["Authorization"] = f"Bearer {api_key or _api_key()}"

    # --- endpoints used in these examples ----------------------------------------------
    def profile(self, username: str) -> dict:
        """One public TikTok profile. `username` may be `name`, `@Name` or a profile URL."""
        return self.run("tiktok/profile", {"username": username})

    def video(self, url: str) -> dict:
        """One public TikTok video or photo post, by URL, short link or numeric id."""
        return self.run("tiktok/video", {"url": url})

    # --- generic job runner -------------------------------------------------------------
    def run(self, endpoint: str, body: dict, *, poll_every: float = 2.0, give_up_after: float = 300) -> dict:
        """Create a job, wait for it, and return the finished job (status `succeeded`)."""
        idempotency_key = str(uuid.uuid4())
        for attempt in range(4):
            response = self.session.post(
                f"{self.base_url}/v1/{endpoint}",
                params={"wait": "true"},
                json=body,
                headers={"Idempotency-Key": idempotency_key},
                timeout=MAX_SYNC_WAIT_SECONDS + 10,
            )
            if response.status_code == 429 and attempt < 3:
                time.sleep(int(response.headers.get("Retry-After", "5")))
                continue
            break

        if response.status_code == 200:
            job = response.json()
        elif response.status_code == 202:
            job = self.wait_for_job(response.json()["id"], poll_every, give_up_after)
        else:
            _raise_for_error(response)

        if job["status"] == "failed":
            error = job.get("error") or {}
            raise DataForTokError(None, error.get("code", "failed"), error.get("message", "job failed"))
        return job

    def get_job(self, job_id: str) -> dict:
        response = self.session.get(f"{self.base_url}/v1/jobs/{job_id}", timeout=30)
        if response.status_code != 200:
            _raise_for_error(response)
        return response.json()

    def wait_for_job(self, job_id: str, poll_every: float = 2.0, give_up_after: float = 300) -> dict:
        deadline = time.monotonic() + give_up_after
        while True:
            job = self.get_job(job_id)
            if job["status"] in ("succeeded", "failed"):
                return job
            if time.monotonic() > deadline:
                raise TimeoutError(f"job {job_id} still {job['status']}; fetch it later with get_job()")
            time.sleep(poll_every)

    def account(self) -> dict:
        """Credit balance and limits. Free."""
        response = self.session.get(f"{self.base_url}/v1/account", timeout=30)
        if response.status_code != 200:
            _raise_for_error(response)
        return response.json()


def first_result(job: dict) -> dict | None:
    """The single result of a profile or video job, or None when TikTok had no data.

    "No data" (a missing, banned, deleted or private item) is not an error: the job succeeds
    with no results and `unavailable` set, and is charged as one result.
    """
    results = job.get("results") or []
    return results[0] if results else None
