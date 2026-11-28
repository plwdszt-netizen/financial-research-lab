"""Validate externally obtained public index history CSV; never synthesize missing observations."""
import csv
import sys
import math
from datetime import date
from pathlib import Path
import json

def validate(path):
    rows = []
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row['date'])
            close = float(row['close'])
            if not math.isfinite(close) or close <= 0:
                raise ValueError(f'Invalid close: {day}')
            rows.append((day, close))
    if len(rows) < 2:
        raise ValueError('Insufficient observations')
    if len({d for d, p in rows}) != len(rows):
        raise ValueError('Duplicate dates')
    rows.sort()
    peak = rows[0][1]
    dd = 0
    for day, close in rows:
        peak = max(peak, close)
        dd = min(dd, close / peak - 1)
    return {'observations': len(rows), 'start': str(rows[0][0]), 'end': str(rows[-1][0]), 'historical_return': rows[-1][1]/rows[0][1]-1, 'max_drawdown': dd, 'calendar_completeness': 'not verified', 'independent_source_check': 'not verified'}

if __name__ == '__main__':
    for path in sys.argv[1:]:
        print(json.dumps({'file': path, **validate(Path(path))}))
    if len(sys.argv) == 1:
        raise SystemExit('No historical CSV supplied')
