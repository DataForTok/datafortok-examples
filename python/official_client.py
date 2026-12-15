"""A TikTok profile with DataForTok's official Python client (Python 3.11+, standard library only).

The client is not on PyPI yet: datafortok.com serves it, and the address changes with each
version, so copy the current one from https://datafortok.com/docs/python-client.

    pip install https://datafortok.com/downloads/datafortok-0.4.0-py3-none-any.whl
    export DATAFORTOK_API_KEY=sk_live_...        # or a free sk_test_... key for sample data
    export DATAFORTOK_BASE_URL=https://api.datafortok.com
    python official_client.py tiktok
"""

from __future__ import annotations

import sys

from datafortok import DataForTok, DataForTokError, JobFailedError


def main() -> int:
    username = sys.argv[1] if len(sys.argv) > 1 else "tiktok"
    api = DataForTok()  # reads DATAFORTOK_API_KEY and DATAFORTOK_BASE_URL

    try:
        # Creates the job, waits for it (the API waits first, then the client polls) and
        # retries 429/5xx with the same Idempotency-Key, so a retry is never charged twice.
        job = api.tiktok_profile({"username": username})
    except JobFailedError as error:  # failed jobs cost nothing
        print(f"job failed ({error.code}): {error}", file=sys.stderr)
        return 1
    except DataForTokError as error:  # branch on error.code, e.g. insufficient_credits
        print(f"API error {error.status} {error.code}: {error.message}", file=sys.stderr)
        return 1

    if job["unavailable"]:  # not_found or private: a finished lookup, charged as one result
        print(f"@{username}: {job['unavailable']['reason']}")
        return 0

    p = job["results"][0]
    print(f"@{p['username']}: {p['followers']:,} followers, {p['likes']:,} likes, {p['videos']} videos")
    print(f"credits left: {api.get_account()['creditsAvailable']:,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
