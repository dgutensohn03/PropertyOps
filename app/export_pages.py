"""Publish the same dashboard using a Python-produced static data snapshot."""
import json
from pathlib import Path
from hashlib import sha256
from shutil import copyfile
from app.seed import generate
from app.etl import transform
from app.dashboard import dashboard_payload

def export(destination: Path = Path('_site')):
    destination.mkdir(parents=True, exist_ok=True)
    static = Path(__file__).parent / 'static'
    payload = dashboard_payload(transform(generate()))
    (destination / 'dashboard.json').write_text(
        json.dumps(payload, allow_nan=False, separators=(',', ':')), encoding='utf-8')
    html = (static / 'index.html').read_text(encoding='utf-8')
    html = html.replace('/static/', './').replace('data-mode="api"', 'data-mode="static"')
    # Content-based cache keys prevent browsers from mixing old CSS/JS with a new HTML release.
    for asset in ('style.css', 'dashboard.js', 'operations.js', 'team.js', 'intelligence.js', 'workspace.js', 'planning.js', 'maintenance.js', 'resources.js', 'experience.js', 'module-adapter.js', 'favicon.svg'):
        digest = sha256((static / asset).read_bytes()).hexdigest()[:12]
        html = html.replace(f'"./{asset}"', f'"./{asset}?v={digest}"')
    (destination / 'index.html').write_text(html, encoding='utf-8')
    for asset in ('style.css', 'dashboard.js', 'operations.js', 'team.js', 'intelligence.js', 'workspace.js', 'planning.js', 'maintenance.js', 'resources.js', 'experience.js', 'module-adapter.js', 'favicon.svg'):
        copyfile(static / asset, destination / asset)
    (destination / 'case-study').mkdir(exist_ok=True)
    copyfile(static / 'case-study.html', destination / 'case-study' / 'index.html')
    (destination / '.nojekyll').touch()

if __name__ == '__main__':
    export()
