"""Prepare a browser-safe analytics snapshot from validated UTC records."""
from app.analytics import summarize
from app.intelligence import evaluate
from app.workspace import health, briefing
from app.planning import forecast, benchmark
from app.maintenance import maintenance_seed, maintenance_summary
from app.resources import resource_seed, resource_summary
from app.reporting import executive_report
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
    maintenance = maintenance_seed({r['property_id'] for r in enriched}, [p['name'] for p in technician_profiles(engine)])
    resources = resource_seed({r['property_id'] for r in enriched})
    return {
        'schema_version': 1,
        'resources': {**resources, 'summary': resource_summary(resources, enriched)},
        'maintenance': {**maintenance, 'summary': maintenance_summary(maintenance['turns'], maintenance['preventive'], '2026-12-01')},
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
        'executive_report': executive_report(enriched),
        'planning': {'forecast': forecast(enriched), 'benchmark': benchmark(enriched)},
        'briefing': briefing(enriched, '2026-12-01T18:00:00Z'),
    }
