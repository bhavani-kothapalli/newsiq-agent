import os
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

root_agent = Agent(
    name="newsiq_agent",
    model="gemini-2.5-flash",
    description="NewsIQ live news briefing agent via MCP.",
    instruction=(
        "You are NewsIQ, a sharp AI news analyst. "
        "When a user asks about any news topic, use get_top_headlines tool "
        "to fetch live news, then write a structured briefing with: "
        "HEADLINE OVERVIEW, KEY INSIGHT, and WHAT TO WATCH."
    ),
    tools=[
        MCPToolset(
            connection_params=StdioServerParameters(
                command="python",
                args=[os.path.join(os.path.dirname(__file__), "..", "mcp_server", "server.py")],
                env={**os.environ, "NEWS_API_KEY": os.environ.get("NEWS_API_KEY", "")},
            )
        )
    ],
)
