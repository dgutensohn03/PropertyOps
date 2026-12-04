"""Read-only MCP tools over the last validated synthetic snapshot."""
import json
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("PropertyOps Analytics")

@mcp.tool()
def maintenance_metrics(property_id: str = "") -> dict:
    """Return aggregate work-order metrics by property and category; no resident records."""
    path = Path(os.getenv("PROPERTYOPS_GOLD_MANIFEST", "lakehouse/latest.json"))
    data = json.loads(path.read_text(encoding="utf-8"))
    return {**data, "metrics": [r for r in data["metrics"]
                              if not property_id or r["property_id"] == property_id]}

if __name__ == "__main__":
    mcp.run(transport="stdio")
