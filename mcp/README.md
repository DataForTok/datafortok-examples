# DataForTok MCP server: setup for Claude Code, Grok Build (Cursor), VS Code and Codex

DataForTok runs a remote [Model Context Protocol](https://modelcontextprotocol.io) server, so your coding agent can look up public TikTok data itself.

- **URL:** `https://api.datafortok.com/mcp` (Streamable HTTP)
- **Auth:** your DataForTok API key as `Authorization: Bearer <key>`. A free `sk_test_` sandbox key returns sample data at no cost; a `sk_live_` key returns real data and spends credits.
- **Get a key:** https://datafortok.com/signup (200 free credits = 100 results once your email is confirmed, no card), then Dashboard → API keys.

Put the key in an environment variable rather than in a config file you might commit:

```bash
export DATAFORTOK_API_KEY=sk_live_...
```

## Claude Code

```bash
claude mcp add --transport http datafortok https://api.datafortok.com/mcp \
  --header "Authorization: Bearer $DATAFORTOK_API_KEY"
```

Check it with `claude mcp list`, or `/mcp` inside a session. Add `--scope project` to share the server (without the key) through `.mcp.json`.

## Grok Build (formerly Cursor)

Cursor was renamed Grok Build on 2026-11-30; the config file and paths did not change. Add this to `.cursor/mcp.json` in your project, or `~/.cursor/mcp.json` for every project:

```json
{
  "mcpServers": {
    "datafortok": {
      "url": "https://api.datafortok.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:DATAFORTOK_API_KEY}"
      }
    }
  }
}
```

`${env:...}` is read from the environment the editor was started from, so start it from a shell where `DATAFORTOK_API_KEY` is set (or set it in your shell profile).

## VS Code (GitHub Copilot agent mode)

`.vscode/mcp.json` in your workspace. VS Code asks for the key the first time the server starts and stores it securely:

```json
{
  "inputs": [
    {
      "type": "promptString",
      "id": "datafortok-api-key",
      "description": "DataForTok API key (sk_live_... or sk_test_...)",
      "password": true
    }
  ],
  "servers": {
    "datafortok": {
      "type": "http",
      "url": "https://api.datafortok.com/mcp",
      "headers": {
        "Authorization": "Bearer ${input:datafortok-api-key}"
      }
    }
  }
}
```

You can also run **MCP: Add Server** from the Command Palette, choose HTTP, and enter the URL above.

## OpenAI Codex (CLI and IDE extension)

`~/.codex/config.toml`:

```toml
[mcp_servers.datafortok]
url = "https://api.datafortok.com/mcp"
bearer_token_env_var = "DATAFORTOK_API_KEY"
```

Codex reads the key from `DATAFORTOK_API_KEY` and sends it as the bearer token. Run `codex mcp list` to confirm.

## Claude.ai, Claude Desktop connectors and ChatGPT

These clients connect to remote servers with OAuth, and the DataForTok server supports it: add `https://api.datafortok.com/mcp` as a custom connector, sign in, approve the app and pick live (with a monthly credit cap) or test. No key is pasted. Guide: https://datafortok.com/docs/connect-claude-chatgpt

## Tools

With a live key the server lists only the tools that key can use (six); a `sk_test_` key lists all eight. Every tool is read-only.

| Tool | What it does | Cost |
|---|---|---|
| `tiktok_profile` | Public profile by username or profile URL: followers, following, likes, videos, verified, private, bio, avatar | 2 credits per result |
| `tiktok_profile_videos` | A user's public videos, newest first (`limit` 1–100, default 20; `nextCursor` for older ones); pinned videos marked `pinned: true` | 1 credit per video returned |
| `tiktok_video` | One video or photo post by URL, short link or id: stats, caption, author, sound, hashtags, mentions, location, media URLs | 2 credits per result |
| `get_job` | A job and its results; pass `offset` to read more of a long result | free |
| `list_jobs` | Your jobs, newest first | free |
| `get_account` | Credit balance, credits held by running jobs, rate limit | free |
| `tiktok_comments`, `tiktok_search` | Comments on a video, keyword search. **Coming soon**: listed only for `sk_test_` keys, sample data | free with a test key |

How the tools behave:

- A scraper tool waits up to 50 seconds for its job. If it is still running, the answer carries the job id; the agent calls `get_job` a little later instead of running the scraper again (which would be a second charge).
- Answers are trimmed to about 20,000 characters; the answer says which `offset` to pass to `get_job` for more.
- Every tool takes only the arguments it lists: a misspelt argument is refused before any job runs.
- A failed job is a tool error and costs nothing. A profile or video TikTok has no data for succeeds with no results and `unavailable` set (`not_found` or `private`), free.
- Tool calls count against your account exactly like HTTP requests: balance, per-key monthly cap, rate limits, the daily limit per account and idempotency all apply. A `daily_limit_reached` or `capacity_reached` error lasts until midnight UTC and charges nothing.

## Prompts to try

- "Use DataForTok to get the TikTok profile `tiktok` and tell me its follower count, total likes and number of videos."
- "Get the 10 newest videos of the TikTok profile `tiktok` with DataForTok and list their plays and likes."
- "Here are three TikTok video URLs. Fetch each with DataForTok and make a table of plays, likes, comments, shares and saves, and the like rate (likes / plays)."
- "Check my DataForTok balance before you start, and tell me what the run will cost."

For guided research workflows (creator analysis, stats tracking, creator comparison) install the DataForTok skills: see the `datafortok-skills` repository.
