"""Get a public TikTok video's stats, caption, author, sound and hashtags.

    export DATAFORTOK_API_KEY=sk_live_...
    python get_video.py https://www.tiktok.com/@user/video/1234567890123456789
    python get_video.py https://vm.tiktok.com/ZMabc123/ 7441852630172419361 --json

Accepted inputs: the browser URL (video or /photo/ post), a vm.tiktok.com / vt.tiktok.com /
tiktok.com/t/ short link, or the bare numeric id.

Notes:
- Play, like, comment, share and save counts are rounded by TikTok once they get large.
- cover/play/download URLs are signed by TikTok and expire about 48 hours after the scrape.
  Download the media you need to keep.
"""

from __future__ import annotations

import argparse
import json
import sys

from minimal_client import DataForTok, DataForTokError, first_result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("urls", nargs="+", help="video URLs, short links or numeric ids")
    parser.add_argument("--json", action="store_true", help="print the full result as JSON")
    args = parser.parse_args()

    api = DataForTok()
    for url in args.urls:
        try:
            job = api.video(url)
        except DataForTokError as error:
            print(f"{url}: refused ({error})", file=sys.stderr)
            continue

        video = first_result(job)
        if video is None:
            # not_found: deleted, hidden, under review or never existed; private: private account
            print(f"{url}: no data ({job['unavailable']['reason']})")
            continue

        if args.json:
            print(json.dumps(video, indent=2, ensure_ascii=False))
            continue

        stats = video["stats"]
        print(f"{video['url']}  ({video['type']}, posted {video['createdAt']})")
        print(f"  by @{video['author']['username']}: {video['description'][:80]!r}")
        print(
            f"  plays {stats['plays']:,} | likes {stats['likes']:,} | comments {stats['comments']:,}"
            f" | shares {stats['shares']:,} | saves {stats['saves']:,}"
        )
        if video["hashtags"]:
            print("  hashtags: " + " ".join(f"#{tag}" for tag in video["hashtags"]))
        if video["music"]:
            print(f"  sound: {video['music']['title']} ({'original' if video['music']['original'] else 'library'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
