"""Build a static demo from real Python analytics and validated synthetic records."""
import json
from pathlib import Path
from shutil import copyfile
from app.seed import generate
from app.etl import transform
from app.analytics import summarize

def export(destination: Path = Path('_site')):
    destination.mkdir(parents=True, exist_ok=True)
    static = Path(__file__).parent / 'static'
    rows = transform(generate())
    properties = sorted({row['property_id'] for row in rows})
    def write(name, data):
        (destination / name).write_text(json.dumps(data, allow_nan=False), encoding='utf-8')
    write('properties.json', properties)
    for prop in [None, *properties]:
        subset = rows if prop is None else [r for r in rows if r['property_id'] == prop]
        key = prop or 'all'
        write(f'summary-{key}.json', summarize(subset))
        write(f'orders-{key}.json', {'total': len(subset), 'items': subset[:25]})
    html = (static / 'index.html').read_text(encoding='utf-8')
    html = html.replace('/static/', './').replace('href="/docs">API documentation', 'href="https://github.com/dgutensohn03/PropertyOps">Source code &amp; case study')
    html = html.replace('Synthetic data · Portfolio demo', 'Python-generated static snapshot · Portfolio demo')
    (destination / 'index.html').write_text(html, encoding='utf-8')
    copyfile(static / 'style.css', destination / 'style.css')
    js = (static / 'dashboard.js').read_text(encoding='utf-8')
    js = js.replace("get('/api/properties')", "get('./properties.json')")
    js = js.replace("get('/api/summary?'+query)", "get('./summary-'+(query.get('property_id')||'all')+'.json')")
    js = js.replace("get('/api/work-orders?'+query)", "get('./orders-'+(query.get('property_id')||'all')+'.json')")
    (destination / 'dashboard.js').write_text(js, encoding='utf-8')
    (destination / '.nojekyll').touch()

if __name__ == '__main__':
    export()
