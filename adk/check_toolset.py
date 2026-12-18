"""Check the DataForTok MCP toolset that the ADK agent uses, without a Gemini model.

    DATAFORTOK_API_KEY=sk_test_... python check_toolset.py

Connects with the same McpToolset settings as datafortok_agent/agent.py, lists the tools, then
calls get_account (free) and tiktok_profile for @tiktok. With a sk_test_ key the profile is
sample data and costs nothing; with a sk_live_ key it is real data and costs 4 credits.
Exits non-zero if any step fails.
"""

import asyncio
import json
import os
import sys

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

EXPECTED = {"tiktok_profile", "tiktok_video", "get_job", "get_account"}


def structured(result) -> dict:
    """The tool's JSON answer: structuredContent if present, else the first text block."""
    if isinstance(result, dict):
        if result.get("structuredContent"):
            return result["structuredContent"]
        for block in result.get("content") or []:
            if block.get("type") == "text":
                return json.loads(block["text"])
    return {"raw": str(result)}


async def main() -> int:
    key = os.environ.get("DATAFORTOK_API_KEY", "").strip()
    if not key:
        print("Set DATAFORTOK_API_KEY (a sk_test_ key is free).", file=sys.stderr)
        return 2
    toolset = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url="https://api.datafortok.com/mcp",
            headers={"Authorization": f"Bearer {key}"},
            timeout=30,
            sse_read_timeout=120,
        ),
        tool_filter=sorted(EXPECTED),
    )
    try:
        tools = {tool.name: tool for tool in await toolset.get_tools()}
        print("tools:", ", ".join(sorted(tools)))
        missing = EXPECTED - tools.keys()
        if missing:
            print("missing tools:", ", ".join(sorted(missing)), file=sys.stderr)
            return 1

        account = structured(await tools["get_account"].run_async(args={}, tool_context=None))
        print("get_account keys:", ", ".join(sorted(account)))

        job = structured(
            await tools["tiktok_profile"].run_async(args={"username": "tiktok"}, tool_context=None)
        )
        print("tiktok_profile:", json.dumps({k: job.get(k) for k in ("status", "mode", "resultCount")}))
        results = job.get("results") or []
        if job.get("status") != "succeeded" or not results:
            print("unexpected answer:", json.dumps(job)[:500], file=sys.stderr)
            return 1
        profile = results[0]
        label = "SAMPLE DATA (test key)" if job.get("mode") == "test" else "live data"
        print(f"{label}: @{profile.get('username')} followers={profile.get('followers')}")
        return 0
    finally:
        await toolset.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
