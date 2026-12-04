"""Call the actual MCP server over stdio; no direct manifest bypass."""
import asyncio
import os
import sys
from pathlib import Path

async def query_gold(topic):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    from app.copilot import QUESTIONS
    if topic not in QUESTIONS:
        raise ValueError("Unsupported question")
    params = StdioServerParameters(command=sys.executable, args=["-m", "data_platform.mcp_server"],
        cwd=str(Path(__file__).resolve().parents[1]), env={**os.environ,
        "PROPERTYOPS_GOLD_MANIFEST": str(Path(os.getenv("PROPERTYOPS_GOLD_MANIFEST", "lakehouse/latest.json")).resolve())})
    async with asyncio.timeout(20):
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                result = await session.call_tool("rank_properties", {"topic": topic})
                if result.isError or not result.structuredContent:
                    raise ValueError("Gold tool returned no structured evidence")
                report = result.structuredContent
                if report.get("question") != QUESTIONS[topic] or report.get("source") != "Delta Gold publication via MCP":
                    raise ValueError("Unexpected tool result")
                return report
