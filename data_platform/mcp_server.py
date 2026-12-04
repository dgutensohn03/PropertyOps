"""Read-only MCP tools over the last validated synthetic snapshot."""
from mcp.server.fastmcp import FastMCP
from data_platform.serving import load_manifest, gold_evidence

mcp = FastMCP("PropertyOps Analytics")

@mcp.tool()
def maintenance_metrics(property_id: str = "") -> dict:
    """Return aggregate work-order metrics by property and category."""
    data = load_manifest()
    return {**data, "metrics": [r for r in data["metrics"] if not property_id or r["property_id"] == property_id]}

@mcp.tool()
def rank_properties(topic: str) -> dict:
    """Rank properties by urgent, cost, or backlog using published Gold data."""
    return gold_evidence(load_manifest(), topic)

if __name__ == "__main__":
    mcp.run(transport="stdio")
