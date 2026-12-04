"""Validate the published Gold manifest and expose bounded analytical evidence."""
import json
import os
import re
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from app.copilot import QUESTIONS

def load_manifest(path=None):
    data = json.loads(Path(path or os.getenv("PROPERTYOPS_GOLD_MANIFEST", "lakehouse/latest.json")).read_text(encoding="utf-8"))
    validate_manifest(data)
    return data

def validate_manifest(data):
    if not isinstance(data, dict) or data.get("classification") != "synthetic demo only" or data.get("grain") != "property_id + category":
        raise ValueError("Unexpected Gold contract")
    if not re.fullmatch(r"[a-f0-9]{64}", data.get("source_sha256", "")):
        raise ValueError("Missing source lineage")
    stamp = datetime.fromisoformat(data["published_at"])
    if stamp.utcoffset() is None:
        raise ValueError("Publication timestamp must include timezone")
    seen = set()
    count = 0
    for row in data["metrics"]:
        key = (row["property_id"], row["category"])
        if not all(isinstance(v, str) and v for v in key) or key in seen:
            raise ValueError("Invalid or duplicate Gold grain")
        seen.add(key)
        values = [row[k] for k in ("orders", "open_orders", "urgent_open")]
        if any(type(v) is not int for v in values) or not 0 <= values[2] <= values[1] <= values[0]:
            raise ValueError("Invalid Gold counts")
        try:
            cost = Decimal(str(row["total_cost"]))
            if not cost.is_finite() or cost < 0 or cost != cost.quantize(Decimal(".01")):
                raise ValueError("Invalid Gold cost")
        except InvalidOperation as exc:
            raise ValueError("Invalid Gold cost") from exc
        count += values[0]
    if type(data["validated_orders"]) is not int or count != data["validated_orders"] or count <= 0:
        raise ValueError("Gold reconciliation failed")

def gold_evidence(data, topic):
    validate_manifest(data)
    if topic not in QUESTIONS:
        raise ValueError("Unsupported question")
    groups = defaultdict(lambda: {"orders": 0, "open_orders": 0, "urgent_open": 0, "cost_cents": 0})
    for row in data["metrics"]:
        group = groups[row["property_id"]]
        for k in ("orders", "open_orders", "urgent_open"):
            group[k] += row[k]
        group["cost_cents"] += int(Decimal(str(row["total_cost"])) * 100)
    metric = {"urgent": "urgent_open", "cost": "cost_cents", "backlog": "open_orders"}[topic]
    ranked = sorted(({"property_id": p, **g} for p, g in groups.items()), key=lambda g: (-g[metric], g["property_id"]))
    return {"question": QUESTIONS[topic], "metric": metric, "records": data["validated_orders"],
            "source": "Delta Gold publication via MCP", "scope": "published synthetic snapshot, all dates",
            "properties": ranked[:5], "total": sum(g[metric] for g in ranked),
            "published_at": data["published_at"], "source_sha256": data["source_sha256"]}
