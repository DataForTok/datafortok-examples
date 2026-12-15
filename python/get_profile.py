"""Look up public TikTok profiles: follower, following, like and video counts.

    export DATAFORTOK_API_KEY=sk_live_...   # or a free sk_test_... key for sample data
    python get_profile.py tiktok
    python get_profile.py tiktok @SomeCreator https://www.tiktok.com/@another --csv profiles.csv

Cost: one result per profile (4 credits). A username that does not exist still succeeds,
with no result and `unavailable.reason = "not_found"`, and is charged as one result.
"""

from __future__ import annotations

import argparse
import csv
import sys

from minimal_client import DataForTok, DataForTokError, first_result

FIELDS = ["username", "nickname", "followers", "following", "likes", "videos", "verified", "private", "id", "bio"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("usernames", nargs="+", help="usernames, @handles or profile URLs")
    parser.add_argument("--csv", help="also write the profiles to this CSV file")
    args = parser.parse_args()

    api = DataForTok()
    rows = []
    for username in args.usernames:
        try:
            job = api.profile(username)
        except DataForTokError as error:
            # 400 validation_failed (bad username), 401, 402 insufficient_credits, 429 ...
            print(f"{username}: refused ({error})", file=sys.stderr)
            if error.code in ("unauthenticated", "insufficient_credits", "api_key_cap_reached"):
                return 1
            continue

        profile = first_result(job)
        if profile is None:
            print(f"{username}: no data ({job['unavailable']['reason']})")
            continue

        rows.append(profile)
        print(
            f"@{profile['username']}: {profile['followers']:,} followers, "
            f"{profile['likes']:,} likes, {profile['videos']:,} videos"
            f"{' (private)' if profile['private'] else ''}"
            f"  [charged {job['creditsCharged']} credits]"
        )

    if args.csv and rows:
        with open(args.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {len(rows)} rows to {args.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
