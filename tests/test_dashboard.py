"""Verify parity between the Python API and the static Pages dataset."""
import json
from fastapi.testclient import TestClient
from app.dashboard import dashboard_payload
from app.seed import generate
from app.etl import transform
from app.analytics import summarize
from app.export_pages import export
from app.main import create_app
from app.db import make_engine, initialize, replace_snapshot

def test_dashboard_enrichment_and_reference():
    rows = transform(generate(50))
    payload = dashboard_payload(rows)
    assert payload['schema_version'] == 1
    assert payload['reference_summary'] == summarize(rows)
    assert all(r['month'] == r['created_at'][:7] for r in payload['records'])
    assert all((r['resolution_hours'] is None) == (r['status'] == 'open') for r in payload['records'])

def test_static_export(tmp_path):
    export(tmp_path)
    data = json.loads((tmp_path / 'dashboard.json').read_text())
    assert len(data['records']) == 1284
    assert data['reference_summary']['total'] == 1284
    assert 'data-mode="static"' in (tmp_path / 'index.html').read_text()
    assert 'href="./style.css?v=' in (tmp_path / 'index.html').read_text()
    assert (tmp_path / 'dashboard.js').exists()

def test_dashboard_api(tmp_path):
    engine = make_engine(f'sqlite:///{tmp_path / "dashboard.db"}')
    rows = transform(generate(30))
    initialize(engine)
    replace_snapshot(engine, rows)
    with TestClient(create_app(engine)) as client:
        assert client.get('/api/dashboard').json() == dashboard_payload(rows)
    engine.dispose()


def test_polished_shell_assets(tmp_path):
    from hashlib import sha256
    export(tmp_path)
    html = (tmp_path / 'index.html').read_text()
    for asset in ('style.css', 'dashboard.js', 'operations.js', 'team.js'):
        digest = sha256((tmp_path / asset).read_bytes()).hexdigest()[:12]
        assert f'./{asset}?v={digest}' in html
    assert 'id="i-close"' in html
    assert 'aria-label="Close details"' in html
    assert 'href="#i-close"' in html
    assert 'class="button destructive" id="delete-order"' in html
    assert (tmp_path / 'case-study' / 'index.html').exists()
