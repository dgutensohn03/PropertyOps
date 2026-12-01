"""Pure analytical functions, independent of HTTP and SQL."""
import pandas as pd

def summarize(rows: list[dict]) -> dict:
    if not rows:
        return dict(total=0, closed=0, open=0, resolution_rate=None,
                    average_hours=None, total_cost=0, categories=[], monthly=[])
    frame = pd.DataFrame(rows)
    frame['created_at'] = pd.to_datetime(frame['created_at'], utc=True)
    frame['closed_at'] = pd.to_datetime(frame['closed_at'], utc=True)
    frame['hours'] = (frame['closed_at'] - frame['created_at']).dt.total_seconds() / 3600
    frame['month'] = frame['created_at'].dt.strftime('%Y-%m')
    closed = frame.loc[frame['status'] == 'closed']
    groups = frame.groupby('category').size()
    monthly = closed.groupby('month')['hours'].mean()
    return dict(total=len(frame), closed=len(closed), open=len(frame)-len(closed),
        resolution_rate=round(100*len(closed)/len(frame),2),
        average_hours=round(float(closed['hours'].mean()),2) if len(closed) else None,
        total_cost=round(float(frame['cost'].sum()),2),
        categories=[dict(category=str(k), count=int(v)) for k,v in groups.items()],
        monthly=[dict(month=str(k), average_hours=round(float(v),2)) for k,v in monthly.items()])
