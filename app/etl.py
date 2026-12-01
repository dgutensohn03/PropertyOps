"""Extract CSV/JSON, validate records, normalize UTC dates, load snapshot."""
import argparse
import csv
import json
import logging
from datetime import timezone
from pathlib import Path
from app.models import WorkOrder
from app.db import make_engine, initialize, replace_snapshot

logger = logging.getLogger(__name__)

def extract(path: Path) -> list[dict]:
    with path.open(encoding='utf-8', newline='') as source:
        if path.suffix.lower() == '.csv':
            return list(csv.DictReader(source))
        if path.suffix.lower() == '.json':
            records = json.load(source)
            if not isinstance(records, list):
                raise ValueError('JSON must contain an array')
            return records
        raise ValueError('Expected CSV or JSON')

def transform(records: list[dict]) -> list[dict]:
    output = []
    seen = set()
    for index, raw in enumerate(records, start=1):
        try:
            item = WorkOrder.model_validate({**raw, 'closed_at': raw.get('closed_at') or None})
            if item.id in seen:
                raise ValueError(f'duplicate ID {item.id}')
            seen.add(item.id)
            row = item.model_dump()
            for key in ('created_at', 'closed_at'):
                row[key] = row[key].astimezone(timezone.utc).isoformat() if row[key] else None
            output.append(row)
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError(f'Invalid record {index}: {exc}') from exc
    if not output:
        raise ValueError('Refusing to replace snapshot with empty input')
    return output

def ingest(engine, path: Path) -> int:
    rows = transform(extract(path))
    initialize(engine)
    replace_snapshot(engine, rows)
    logger.info('Imported %d work orders', len(rows))
    return len(rows)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    ingest(make_engine(), parser.parse_args().path)
