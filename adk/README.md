# DataForTok with Google ADK (Agent Development Kit)

An [ADK](https://adk.dev) agent that answers questions about public TikTok profiles, profile videos and videos through the DataForTok remote MCP server (`https://api.datafortok.com/mcp`, Streamable HTTP, `Authorization: Bearer <API key>`).

## Setup

```bash
cd adk
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # google-adk with MCP support, Python 3.10+
export DATAFORTOK_API_KEY=sk_test_...     # https://datafortok.com/dashboard/keys
export GOOGLE_API_KEY=...                 # for the Gemini model, as for any ADK agent
```

A `sk_test_` key is free and returns sample data; a `sk_live_` key returns real data at 2 credits per profile or video and 1 credit per video of a profile's video list (200 free credits = 100 results once your email is confirmed, no card).

## Check the connection (no model needed)

```bash
python check_toolset.py
```

It lists the DataForTok tools, calls `get_account` (free) and looks up `@tiktok` with `tiktok_profile`. With a `sk_test_` key the profile is sample data and the script says so.

## Run the agent

```bash
adk web            # then pick datafortok_agent in the browser
# or
adk run datafortok_agent
```

Try: "How many followers does @tiktok have?" or "Get the plays, likes and saves of this TikTok video: <URL>".

## How it connects

[`datafortok_agent/agent.py`](datafortok_agent/agent.py):

```python
McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://api.datafortok.com/mcp",
        headers={"Authorization": f"Bearer {DATAFORTOK_API_KEY}"},
        timeout=30,
        sse_read_timeout=120,
    ),
    tool_filter=["tiktok_profile", "tiktok_video", "get_job", "get_account"],
)
```

With a live key the server lists six tools: `tiktok_profile`, `tiktok_profile_videos`, `tiktok_video`, `get_job`, `list_jobs` and `get_account` (a `sk_test_` key also lists `tiktok_comments` and `tiktok_search`, which are coming soon and return sample data). Add `tiktok_profile_videos` to `tool_filter` to let the agent read a profile's videos, or remove `tool_filter` to give it every tool the key can use. A scraper tool waits up to 50 seconds for its job; if the job is still running it answers with a job id, and the agent calls `get_job` with it.

Docs: https://datafortok.com/docs/mcp-server
