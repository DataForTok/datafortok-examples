# TikTokApi (open source) not working? Fixes first, then when to use a hosted API

*Updated 2026-12-15. Written by the DataForTok team, so we have an interest in the last section; the fixes in the first sections are for everyone.*

[TikTokApi](https://github.com/davidteather/TikTok-Api) by David Teather is the best-known unofficial Python library for public TikTok data (MIT, about 6.8k stars). It drives a real browser through Playwright and needs an `ms_token` cookie from tiktok.com. When it stops working, it is usually not your code: TikTok changed something, or it decided your session looks like a bot.

## The errors you are most likely seeing

| Symptom | What it usually means | Try this |
|---|---|---|
| `EmptyResponseException` | TikTok answered with nothing because it flagged the request as a bot. The project's README says exactly this. | Fresh `ms_token`, fewer requests, a residential proxy, run with a visible browser (not headless) |
| `'...' object has no attribute ...` on the browser | Playwright browsers are not installed | `python -m playwright install` |
| A coroutine printed instead of data | The methods are async | `await` them inside `async with TikTokApi() as api:` |
| Empty `userInfo` / fields missing | TikTok returned a page shape the library does not parse yet, or a login wall | Upgrade (`pip install -U TikTokApi`), check the newest issues |
| Works locally, fails on a server | Datacenter IPs are blocked far more often than home IPs | Proxy, or run the scrape somewhere with a residential IP |

## Fix checklist (in order)

1. **Upgrade** the library and the browsers:
   ```bash
   pip install -U TikTokApi
   python -m playwright install
   ```
2. **Get a fresh `ms_token`.** Open tiktok.com in your browser, open developer tools, find the `msToken` cookie and copy its value into the `ms_token` environment variable. Tokens go stale.
3. **Slow down.** Use `num_sessions=1` and `sleep_after=3` (as in the project's quick start), and add pauses between calls.
4. **Try a visible browser.** Headless browsers are easier to detect. Running with a visible window often gets further.
5. **Use a proxy.** The project's README says you may need one to scrape TikTok, and supports proxy providers in `create_sessions`.
6. **Search the issues**, newest first: https://github.com/davidteather/TikTok-Api/issues. When TikTok changes its site, many people hit the same error on the same day, and a fix or workaround often appears there.

If all six work for you, keep using TikTokApi: it is free and open source.

## When a hosted API is the better trade

Consider a hosted API when:

- you need it to run unattended on a server (cron, a backend, an AI agent) without babysitting tokens, browsers and proxies;
- a broken scrape costs you more than a fraction of a cent per result;
- you cannot run a browser where your code runs (serverless functions, n8n, notebooks in the cloud).

Options include Apify actors, ScrapeCreators, EnsembleData, TikAPI, Bright Data and DataForTok. Compare their per-result prices and which endpoints each actually serves today.

## The same two calls with DataForTok

DataForTok is a TikTok data API built for AI agents: public data only, no TikTok login, pay per result. It returns public TikTok data as JSON from five endpoints: profiles, videos, comments, keyword search and a profile's videos. This guide uses **profiles** and **videos**. No browser, no `ms_token`, no proxy on your side.

TikTokApi (async, needs Playwright and an `ms_token`):

```python
from TikTokApi import TikTokApi
import asyncio, os

async def main():
    async with TikTokApi() as api:
        await api.create_sessions(ms_tokens=[os.environ["ms_token"]], num_sessions=1, sleep_after=3)
        user_info = await api.user("tiktok").info()
        video_info = await api.video(url="https://www.tiktok.com/@user/video/1234567890123456789").info()

asyncio.run(main())
```

DataForTok (plain HTTP, `pip install requests`):

```python
import os, requests

API = "https://api.datafortok.com"
headers = {"Authorization": f"Bearer {os.environ['DATAFORTOK_API_KEY']}"}

profile_job = requests.post(f"{API}/v1/tiktok/profile?wait=true", headers=headers,
                            json={"username": "tiktok"}, timeout=70).json()
video_job = requests.post(f"{API}/v1/tiktok/video?wait=true", headers=headers,
                          json={"url": "https://www.tiktok.com/@user/video/1234567890123456789"}, timeout=70).json()

print(profile_job["results"][0]["followers"])
print(video_job["results"][0]["stats"])  # plays, likes, comments, shares, saves
```

`?wait=true` returns the finished job in the same response (it waits up to 60 seconds). If the job is still running you get `202` with a job id; fetch `GET /v1/jobs/{id}` a few seconds later. [`python/minimal_client.py`](../python/minimal_client.py) handles that, retries and errors for you.

### Field mapping

| What you want | TikTokApi | DataForTok result field |
|---|---|---|
| Follower count | `user_info["userInfo"]["stats"]["followerCount"]` | `followers` (exact) |
| Total likes | `...["stats"]["heartCount"]` | `likes` |
| Video count | `...["stats"]["videoCount"]` | `videos` |
| Private account | `...["user"]["privateAccount"]` | `private` |
| Video plays / likes / comments / shares / saves | `video_info["stats"]` | `stats.plays`, `stats.likes`, `stats.comments`, `stats.shares`, `stats.saves` |
| Caption, hashtags | `desc`, `textExtra` | `description`, `hashtags`, `mentions` |
| Sound | `music` | `music {title, authorName, original, ...}` |

(TikTokApi's raw dictionaries follow TikTok's page data and can change; check `as_dict` on your version.)

### Cost and limits

- 4 credits per profile or video, 1 credit per item of a list (comments, search results, a profile's videos); a new account gets 400 free credits (100 profiles or videos) once the email is confirmed, no card. Credits never expire.
- Credit packs: $10 for 20,000 credits ($2.00 per 1,000 profiles or videos), $80 for 200,000 ($1.60 per 1,000), $600 for 2,000,000 ($1.20 per 1,000); list items cost $0.50, $0.40 and $0.30 per 1,000. Prices checked 2026-12-19.
- Failed jobs cost nothing. A username or video TikTok has no data for (deleted, banned, private video) succeeds with no results and is charged as one result.
- Free `sk_test_` sandbox keys return sample data, so you can build and test without spending credits.

Docs: https://datafortok.com/docs · Profile: https://datafortok.com/docs/tiktok-profile · Video: https://datafortok.com/docs/tiktok-video
