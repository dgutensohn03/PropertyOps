"""Deterministic evidence and optional local LLM interpretation of synthetic data."""
import json
import os
from collections import defaultdict
from decimal import Decimal
from urllib.request import Request, urlopen

QUESTIONS = {
    "urgent": "Which properties have the most urgent open work orders?",
    "cost": "Which properties have the highest recorded maintenance costs?",
    "backlog": "Which properties have the largest open work-order backlog?",
}

def evidence(rows, topic):
    if topic not in QUESTIONS:
        raise ValueError("Unsupported question")
    groups = defaultdict(lambda: {"orders": 0, "open_orders": 0, "urgent_open": 0, "cost_cents": 0})
    for row in rows:
        g = groups[row["property_id"]]
        g["orders"] += 1
        g["open_orders"] += int(row["status"] == "open")
        g["urgent_open"] += int(row["status"] == "open" and row["priority"] == "urgent")
        g["cost_cents"] += int((Decimal(str(row["cost"])) * 100).quantize(Decimal("1")))
    key = {"urgent": "urgent_open", "cost": "cost_cents", "backlog": "open_orders"}[topic]
    ranked = sorted(({"property_id": p, **g} for p, g in groups.items()),
                    key=lambda g: (-g[key], g["property_id"]))
    return {"question": QUESTIONS[topic], "metric": key, "records": len(rows),
            "source": "PropertyOps work_orders snapshot", "scope": "all records, all dates",
            "properties": ranked[:5], "total": sum(g[key] for g in ranked)}

def interpret(report):
    """Optional Ollama local inference; never expose arbitrary tools or raw records."""
    model = os.getenv("PROPERTYOPS_OLLAMA_MODEL")
    if not model:
        return {"mode": "analytics", "answer": None}
    payload = {"model": model, "stream": False, "messages": [
        {"role": "system", "content": "You are a property operations analyst. Use only the supplied aggregate evidence. Explain limitations. Do not invent causes, values, or actions taken. Recommend a human review in plain text."},
        {"role": "user", "content": json.dumps(report)}
    ]}
    req = Request("http://127.0.0.1:11434/api/chat", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as response:
            answer = json.load(response)["message"]["content"]
        return {"mode": "local-llm", "answer": answer}
    except (OSError, ValueError, KeyError, TypeError):
        return {"mode": "analytics", "answer": None, "warning": "Local model unavailable; evidence only."}
