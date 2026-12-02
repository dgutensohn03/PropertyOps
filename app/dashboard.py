"""Prepare a browser-safe analytics snapshot from validated UTC records."""
from app.analytics import summarize
from app.intelligence import evaluate
from app.workspace import health, briefing
from app.planning import forecast, benchmark
from app.operations import enrich, technician_profiles

def dashboard_payload(rows: list[dict], engine=None) -> dict:
    rows, residents, events = enrich(rows, engine)
    enriched = []
    from datetime import datetime
    for row in rows:
        created = datetime.fromisoformat(row['created_at'])
        closed = datetime.fromisoformat(row['closed_at']) if row['closed_at'] else None
        enriched.append({
            **row,
            'month': created.strftime('%Y-%m'),
            'resolution_hours': (closed - created).total_seconds() / 3600 if closed else None,
        })
    return {
        'schema_version': 1,
        'properties': sorted({row['property_id'] for row in enriched}),
        'records': enriched,
        'residents': residents,
        'technicians': ['Unassigned', *[p['name'] for p in technician_profiles(engine)]],
        'technician_profiles': technician_profiles(engine),
        'demo_as_of': '2026-12-01T18:00:00Z',
        'history': events,
        'reference_summary': summarize(rows),
        'intelligence': evaluate(enriched),
        'health': health(enriched),
        'planning': {'forecast': forecast(enriched), 'benchmark': benchmark(enriched)},
        'briefing': briefing(enriched, '2026-12-01T18:00:00Z'),
    }
