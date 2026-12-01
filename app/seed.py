"""Deterministic fictional data, with no real residents or employer data."""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

def generate(count: int = 1284, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = []
    for i in range(count):
        created = start + timedelta(hours=rng.randrange(24 * 180))
        closed = rng.random() < .92
        duration = rng.randint(2, 72)
        rows.append(dict(id=f'WO-{i+1:05}', property_id=f'P-{rng.randint(1,12):02}',
            category=rng.choice(['HVAC','Plumbing','Electrical','Appliances','Other']),
            priority=rng.choice(['normal','normal','normal','urgent']),
            status='closed' if closed else 'open', created_at=created.isoformat(),
            closed_at=(created+timedelta(hours=duration)).isoformat() if closed else None,
            cost=round(rng.uniform(20,400),2) if closed else 0))
    return rows

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('data/demo.json'))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(generate(), indent=2), encoding='utf-8')
    print(f'Wrote {args.output}')
