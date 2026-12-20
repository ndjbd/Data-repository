"""Rebuild the figure records from the expanded archive, without network access."""
import argparse
import csv
import math
from pathlib import Path

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('root', nargs='?', type=Path, default=here.parents[2])
opts = parser.parse_args()
output = opts.root / 'outputs'
results = output / 'Land Value' / 'Results'

def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def equal(lhs, rhs):
    assert math.isclose(lhs, rhs, rel_tol=1e-9, abs_tol=1e-7), (lhs, rhs)

rows = []
def record(panel, group, comparison, unit, value, **fields):
    rows.append(dict(panel=panel, group=group, comparison=comparison,
                     unit=unit, value=value, **fields))

series = read(output / 'Ag' / 'Analysis' / 'Economy' / 'TimeSeries.csv')
accounts = {r['group']: r for r in read(results / 'fixed_footprint.csv')}
intervals = read(results / 'exposure_summary.csv')
assert len(series) == 51
for i, rec in enumerate(series):
    start, end = int(rec['start']), int(rec['end'])
    assert (start, end) == (1951 + i, 1975 + i)
    total = float(rec['vegetation'])
    north = float(rec['north_veg'])
    assert 0 <= north <= total
    for group, area in [('North', north), ('South', total - north)]:
        record('a', group, '25-year window', '1000 km2', area / 1000,
               first_year=start, last_year=end)

full = accounts['All']
for panel in ('b', 'c'):
    for key, start in [('Earlier', 1976), ('Recent', 2001)]:
        end = start + 24
        item = accounts[key]
        label = f'{start}–{end}'
        series_row = series[start - 1951]
        for col, field in [('farm_km2', 'area'), ('gross_AUD', 'flow')]:
            equal(float(item[col]), float(series_row[field]))
        equal(float(item['crop_AUD']) + float(item['livestock_AUD']), float(item['gross_AUD']))
        for group, ratio, input_field in [('Farmland', 'farm_pct', 'farm_km2'),
                                           ('Gross value', 'output_pct', 'gross_AUD')]:
            check = 100 * float(item[input_field]) / float(full[input_field])
            equal(check, float(item[ratio]))
            if panel == 'b':
                record(panel, group, label, 'percent of corresponding screened total',
                       float(item[ratio]), first_year=start, last_year=end)
        if panel == 'c':
            for group, source in [('Crops', 'crop_AUD'), ('Livestock', 'livestock_AUD')]:
                record(panel, group, label, 'AUD billion', float(item[source]) / 1e9,
                       first_year=start, last_year=end)

specs = [
    ('SA2 only', 'gross_SA2', 'unlimited', '0'),
    ('SA2 + use', 'gross_SA2_use', 'unlimited', '0'),
    ('≤50 km', 'gross_SA2_use', '50', '0'),
    ('≤25 km', 'gross_SA2_use', '25', '0'),
    ('No urban cells', 'gross_SA2_use', 'unlimited', '1'),
]
for label, account, distance, exclude in specs:
    row, = [r for r in intervals if (r['account'], r['limit_km'], r['no_urban'])
            == (account, distance, exclude)]
    value = float(row['gap_pp'])
    low, high = float(row['lo3']), float(row['hi3'])
    equal(value, float(row['candidate_pct']) - float(row['other_pct']))
    equal(float(row['covered_pct']), 100 * float(row['target_weight']) /
          float(accounts['Earlier']['gross_AUD']))
    assert low < value < high and int(row['regions']) <= int(row['strata'])
    record('d', 'Earlier', label, 'percentage points', value, first_year=2001,
           last_year=2025, lower_95=low, upper_95=high, block_years=3, draws=10000,
           account=account, limit_km=distance, no_urban=exclude, sa2_count=row['regions'],
           strata=row['strata'], covered_pct=row['covered_pct'], candidate_pct=row['candidate_pct'],
           other_pct=row['other_pct'])

assert len(rows) == 115
with (here / 'Fig4.csv').open('w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, list(dict.fromkeys(key for r in rows for key in r)))
    writer.writeheader()
    writer.writerows(rows)
print('Verified 115 plotted values, including five paired differences and their intervals.')
