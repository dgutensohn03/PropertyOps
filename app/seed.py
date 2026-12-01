"""Deterministic fictional data, with no real residents or employer data."""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

def generate(count: int = 1284, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    # Fixed demo clock keeps exports and tests reproducible.
    anchor = datetime(2026, 12, 1, 18, tzinfo=timezone.utc)
    rows = []
    for i in range(count):
        recent = i >= int(count * .12) + int(count * .78)
        age = rng.uniform(0.25, 12) if recent else rng.uniform(13, 180)
        created = anchor - timedelta(hours=int(age * 24))
        month = created.month
        category = rng.choices(['HVAC','Plumbing','Electrical','Appliances','Other'],
            weights=[35 if month in (6,7,8,11,12) else 18,28,12,18,17])[0]
        priority = rng.choices(['normal','urgent'], weights=[88,12])[0]
        closed = rng.random() < (.40 if recent else .985)
        duration = min(int(age * 24), max(1, int(rng.lognormvariate(2.6 if priority=='urgent' else 3.4,.8))))
        property_id = f'P-{rng.choices(range(1,13),weights=[15,12,10,9,8,7,6,6,5,5,4,3])[0]:02}'
        cost = round(rng.uniform(18, {'HVAC':650,'Plumbing':420,'Electrical':290,'Appliances':510,'Other':180}[category]),2) if closed else 0
        rows.append(dict(id=f'WO-{i+1:05}', property_id=property_id, category=category,
            priority=priority, status='closed' if closed else 'open', created_at=created.isoformat(),
            closed_at=(created+timedelta(hours=duration)).isoformat() if closed else None, cost=cost))
    return rows

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('data/demo.json'))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(generate(), indent=2), encoding='utf-8')
    print(f'Wrote {args.output}')
