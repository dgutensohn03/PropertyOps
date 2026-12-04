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
    from app.copilot import evidence, QUESTIONS
    copilot = destination / 'copilot'
    copilot.mkdir(exist_ok=True)
    page = (static / 'copilot.html').read_text(encoding='utf-8')
    page = page.replace('/static/style.css', '../style.css').replace('/static/copilot.js', './copilot.js').replace('data-mode="api"', 'data-mode="static"')
    (copilot / 'index.html').write_text(page, encoding='utf-8')
    copyfile(static / 'copilot.js', copilot / 'copilot.js')
    rows = transform(generate())
    (copilot / 'evidence.json').write_text(json.dumps({topic: evidence(rows, topic) for topic in QUESTIONS}), encoding='utf-8')
    copyfile(static / 'question-router.js', copilot / 'question-router.js')
    page = (copilot / 'index.html').read_text(encoding='utf-8').replace('/static/question-router.js', './question-router.js')
    (copilot / 'index.html').write_text(page, encoding='utf-8')
    platform = destination / 'data-platform'
    platform.mkdir(exist_ok=True)
    page = (static / 'data-platform.html').read_text(encoding='utf-8').replace('/static/style.css', '../style.css').replace('/static/data-platform.js', './data-platform.js').replace('data-mode="api"', 'data-mode="static"')
    (platform / 'index.html').write_text(page, encoding='utf-8')
    copyfile(static / 'data-platform.js', platform / 'data-platform.js')
    (destination / '.nojekyll').touch()

if __name__ == '__main__':
    export()
