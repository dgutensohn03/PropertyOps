import asyncio
import json
import pytest
from data_platform.client import query_gold

def test_real_stdio_roundtrip(tmp_path, monkeypatch):
    pytest.importorskip("mcp")
    path = tmp_path / "latest.json"
    path.write_text(json.dumps({"classification":"synthetic demo only","grain":"property_id + category",
        "source_sha256":"b"*64,"published_at":"2026-12-01T00:00:00+00:00","validated_orders":2,
        "metrics":[{"property_id":"P-01","category":"HVAC","orders":2,"open_orders":1,"urgent_open":1,"total_cost":"15.00"}]}))
    monkeypatch.setenv("PROPERTYOPS_GOLD_MANIFEST", str(path))
    report = asyncio.run(query_gold("cost"))
    assert report["total"] == 1500
    assert report["source"] == "Delta Gold publication via MCP"
