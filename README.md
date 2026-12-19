# DataForTok examples: TikTok profile and video data in Python, Node.js, curl and MCP

**[DataForTok](https://datafortok.com): public TikTok data for AI agents, with a spending cap you can set on every key and a reason for every empty result.** This repository has small, runnable examples for its REST API and its remote MCP server.

> DataForTok is an independent API for public TikTok data. It is not affiliated with TikTok or ByteDance, and not affiliated with DataForSEO.

| | |
|---|---|
| API base URL | `https://api.datafortok.com` |
| MCP server | `https://api.datafortok.com/mcp` (Streamable HTTP) |
| Auth | `Authorization: Bearer <API key>` |
| Docs | https://datafortok.com/docs · [llms.txt](https://datafortok.com/llms.txt) · [OpenAPI](https://datafortok.com/openapi.json) |
| Free start | 200 credits (100 results) once your email is confirmed, no card · free `sk_test_` sandbox keys return sample data |

## What you can fetch

| Endpoint | Returns |
|---|---|
| `POST /v1/tiktok/profile` `{"username"}` | followers, following, total likes, video count, verified, private, bio, avatar, user id |
| `POST /v1/tiktok/video` `{"url"}` | plays, likes, comments, shares, saves, caption, author, duration, sound, hashtags, mentions, location, cover and media URLs |
| `POST /v1/tiktok/profile-videos` `{"username", "limit"}` | a user's public videos, newest first, each with the same fields as a video; pinned videos marked `pinned: true` where their date puts them. `limit` 1–100 (default 20); `nextCursor` pages back through the whole profile |
| `POST /v1/tiktok/comments`, `/v1/tiktok/search` | **coming soon**: with a live key these return `endpoint_not_enabled` (free) until they launch |

## Quick start

```bash
export DATAFORTOK_API_KEY=sk_live_...   # https://datafortok.com/dashboard/keys
curl -X POST "https://api.datafortok.com/v1/tiktok/profile?wait=true" \
  -H "Authorization: Bearer $DATAFORTOK_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "tiktok"}'
```

`?wait=true` returns the finished job, with `results`, in the same response (the API waits up to 60 seconds). If the job is still running you get `202` and a job id: fetch `GET /v1/jobs/{id}` a few seconds later.

## Examples

| Folder | What's inside | Run |
|---|---|---|
| [`python/`](python) | `official_client.py` (the official `datafortok` client), `minimal_client.py` (plain `requests`: sync wait, polling, retries, idempotency, errors), `get_profile.py`, `get_video.py` | `pip install -r python/requirements.txt` then `python python/get_profile.py tiktok` |
| [`node/`](node) | `official-client.mjs` (the official `@datafortok/client`), `datafortok.mjs` (plain `fetch`, no dependencies, Node 20.3+), `get-profile.mjs`, `get-video.mjs` | `node node/get-profile.mjs tiktok` |
| [`curl/`](curl) | `profile.sh`, `video.sh`, `poll-job.sh`, `account.sh` | `./curl/profile.sh tiktok` |
| [`notebooks/`](notebooks) | Jupyter notebook: profiles and videos into pandas, engagement rates, CSV | open in Jupyter or Colab |
| [`mcp/`](mcp) | MCP setup for Claude Code, Grok Build (Cursor), VS Code and Codex, plus prompts to try | — |
| [`adk/`](adk) | A Google ADK agent on the DataForTok MCP server, plus `check_toolset.py` to test the connection without a model | `pip install -r adk/requirements.txt` then `python adk/check_toolset.py` |
| [`guides/tiktokapi-not-working.md`](guides/tiktokapi-not-working.md) | Fixes for the open-source TikTokApi library, and the same calls with DataForTok | — |

All examples read the key from `DATAFORTOK_API_KEY`. With a `sk_test_` key they run for free on sample data.

## Official clients

DataForTok has official clients for Python ([`datafortok` on PyPI](https://pypi.org/project/datafortok/)) and TypeScript/JavaScript ([`@datafortok/client` on npm](https://www.npmjs.com/package/@datafortok/client)). Docs: [Python client](https://datafortok.com/docs/python-client), [TypeScript client](https://datafortok.com/docs/typescript-client).

```bash
# Python 3.11+, standard library only
pip install datafortok
# Node 20.3+, no dependencies
npm install @datafortok/client
```

```python
from datafortok import DataForTok          # also AsyncDataForTok, DataForTokError

api = DataForTok()                         # reads DATAFORTOK_API_KEY and DATAFORTOK_BASE_URL
job = api.tiktok_profile({"username": "tiktok"})
print(job["results"][0]["followers"])
```

```js
import { DataForTok, DataForTokError } from "@datafortok/client";

const api = new DataForTok({ apiKey: process.env.DATAFORTOK_API_KEY, baseUrl: "https://api.datafortok.com" });
const job = await api.run("tiktokProfile", { username: "tiktok" });
console.log(job.results[0].followers);
```

Both create the job, wait for it, retry `429`/`5xx` with the same `Idempotency-Key` and raise typed errors (`DataForTokError` carries the API's error `code`). Full examples: [`python/official_client.py`](python/official_client.py), [`node/official-client.mjs`](node/official-client.mjs). The plain-HTTP clients in `python/` and `node/` need no install at all.

## Response shape

A finished profile job (`200`):

```json
{
  "id": "6753a1f09c2e4b7d8a3f1e52",
  "statusUrl": "/v1/jobs/6753a1f09c2e4b7d8a3f1e52",
  "scraper": "tiktok.profile",
  "status": "succeeded",
  "mode": "live",
  "input": { "username": "cedar.and.clay" },
  "error": null,
  "unavailable": null,
  "resultCount": 1,
  "creditsCharged": 2,
  "results": [
    {
      "username": "cedar.and.clay",
      "nickname": "Cedar & Clay Ceramics",
      "followers": 184320,
      "following": 312,
      "likes": 4871045,
      "videos": 268,
      "verified": false,
      "avatarUrl": "https://cdn.example.com/avatars/cedar.jpg",
      "bio": "Wheel-thrown stoneware. Glaze tests every Friday.",
      "id": "6798421357902468135",
      "private": false
    }
  ],
  "nextCursor": null
}
```

(Made-up account; the real response also carries timestamps, `cache` and `resultsExpireAt`.)

## Pricing and behaviour

- **2 credits per profile or video**, **1 credit per video** of a profile's video list. Packs: $10 / 20,000 credits ($1.00 per 1,000 profiles or videos), $80 / 200,000 ($0.80 per 1,000), $600 / 2,000,000 ($0.60 per 1,000); profile videos $0.50 down to $0.30 per 1,000 videos. Prepaid, no subscription; credits never expire. Prices checked 2026-12-19: see https://datafortok.com/pricing for current prices.
- **Charged only when a job succeeds.** A failed job costs nothing.
- **No data from TikTok** (a deleted video, a username that does not exist, a private account's video) is not an error: the job succeeds with `results: []` and `unavailable.reason` set to `not_found` or `private`, free.
- **Profile counts are exact; video counts are rounded by TikTok** once large.
- **Media URLs expire** about 48 hours after the scrape (the sound's URL after about 6 hours). Download what you need to keep.
- **Rate limits:** 120 job-creating requests and 600 reads per 60 seconds per account. `429` comes with `Retry-After`. Live jobs on the real-data endpoints also have a daily limit per account (8,000 a day once the account has bought credits, 100 a day on the free credits alone); past it the API answers `429 daily_limit_reached` until midnight UTC and charges nothing.
- **Retries are safe** with an `Idempotency-Key` header: the same key within 24 hours returns the original job.
- **Errors** use one envelope: `{"error": {"code", "message", "details", "requestId"}}` (e.g. `validation_failed`, `unauthenticated`, `insufficient_credits`, `rate_limited`, `daily_limit_reached`).

## Using it from an AI agent

Connect the MCP server (see [`mcp/`](mcp)) and ask in plain language, for example: *"Get the TikTok profile `tiktok` with DataForTok and summarise its follower and like counts."* For multi-step research workflows, install the [DataForTok skills](https://github.com/DataForTok/datafortok-skills): `npx skills add DataForTok/datafortok-skills`.

## License

MIT. See [LICENSE](LICENSE).
