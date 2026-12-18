"""An ADK agent that looks up public TikTok profiles and videos with the DataForTok MCP server.

Run it with `adk web` or `adk run datafortok_agent` from the `adk/` folder. It needs:
- DATAFORTOK_API_KEY: a DataForTok key (sk_test_... for free sample data, sk_live_... for real data)
- GOOGLE_API_KEY (or Vertex AI settings) for the Gemini model, as for any ADK agent
"""

import os

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

DATAFORTOK_MCP_URL = "https://api.datafortok.com/mcp"
DATAFORTOK_API_KEY = os.environ["DATAFORTOK_API_KEY"]

datafortok_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=DATAFORTOK_MCP_URL,
        headers={"Authorization": f"Bearer {DATAFORTOK_API_KEY}"},
        # Scraper tools wait up to 50 s for their job on the server.
        timeout=30,
        sse_read_timeout=120,
    ),
    # Profile and video lookups plus the free job and account tools.
    tool_filter=["tiktok_profile", "tiktok_video", "get_job", "get_account"],
)

root_agent = Agent(
    model="gemini-flash-latest",
    name="datafortok_agent",
    instruction=(
        "You answer questions about public TikTok profiles and videos with the DataForTok tools. "
        "Use tiktok_profile for an account and tiktok_video for a video URL. If a tool answers with "
        "a job id and status 'running', call get_job with that id instead of calling the tool again. "
        "If a result has mode 'test', it is sample data: say so and do not present it as real."
    ),
    tools=[datafortok_tools],
)
