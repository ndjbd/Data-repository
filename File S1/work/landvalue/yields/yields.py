"""Rebuild the wheat exposure maps and estimate yield associations.

Run python work/landvalue/yields/yields.py [extracted archive root].
All outputs are written next to this script. Only NumPy and the standard library are used.
"""
from pathlib import Path
from collections import Counter
import csv
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[2]
NAMES = ('New South Wales', 'Victoria', 'Queensland', 'South Australia', 'Western Australia')
SHORT = ('NSW', 'Vic', 'Qld', 'SA', 'WA')
YEARS = np.arange(2001, 2022)
T20 = 2.0859634472658364   # two-sided 95% intervals with 20 degrees of freedom


def read(relative):
    with (ROOT / relative).open(encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


def save(name, rows):
    with (HERE / (name + '.csv')).open('w', encoding='utf-8-sig', newline='') as fh:
        out = csv.DictWriter(fh, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


# Allocated 2020-21 wheat hectares on non-irrigated cropping land.
season = np.load(ROOT / 'work/ag2/seasons.npz', allow_pickle=False)
climate = np.load(ROOT / 'work/ag/climate.npz', allow_pickle=False)
grid = np.load(ROOT / 'work/ag/survey/grid.npz', allow_pickle=False)
ids = season['ids']
assert len(np.unique(ids)) == len(ids) and season['valid'].all()
region = grid['sa2'].ravel()[ids]
st = grid['ste'].ravel()[ids]
land = np.load(ROOT / 'work/ag/land/grid30.npz', allow_pickle=False)['area']
assert np.isin(st, np.arange(1, 6)).all()
assert ((region[region > 0] // 100000000) == st[region > 0]).all()
cropping = land[2].ravel()[ids]
assert np.array_equal(ids, np.flatnonzero(
    ((land[2] + land[5]).ravel() > 0) & np.isin(grid['ste'].ravel(), np.arange(1, 6))))
codes, ix = np.unique(region, return_inverse=True)
ix = ix.ravel()
areas = {}
for r in read('outputs/Ag2/Analysis/WheatAreas.csv'):
    try:
        ha = float(r['area'])
    except ValueError:
        ha = 0.0
    areas[int(r['region'])] = ha
available = np.bincount(ix, cropping)   # km2
assigned = np.minimum(100 * available, np.array([areas.get(n, 0.0) for n in codes]))
w = cropping * np.divide(assigned, available, out=np.zeros_like(assigned), where=available > 0)[ix]
assert np.allclose(np.bincount(ix, w), assigned) and np.all(w <= 100 * cropping + 1e-8)
assert (region[w > 0] > 0).all()
early = np.isin(ids, climate['ids'][climate['grade'][1] > 0])
assert np.array_equal(early, np.isin(ids, climate['ids'][climate['transition'] >= 2]))
event = season['AprOct']
assert event.shape == (51, len(ids)) and np.array_equal(event, season['hot'] & season['dry'])
ref, recent = event[5:30].mean(0), event[30:].mean(0)
np.savez_compressed(HERE / 'WheatMap.npz', ids=ids, weight=w, ref=ref, recent=recent, early=early, st=st)

# State and pooled means use fixed hectares. The state model includes all represented land.
state_masks = st[:, None] == np.arange(1, 6)
wstate = w[:, None] * state_masks
state_shares = wstate / wstate.sum(0)
exposure_rows = []
for group, select in [('All wheat', w > 0), ('Earlier candidates', (w > 0) & early)]:
    for i, label in enumerate(('Five states',) + NAMES):
        z = select if i == 0 else (select & (st == i))
        area = w[z].sum()
        published = sum(areas[j] for j in range(1, 6)) if i == 0 else areas[i]
        a, b = [100 * np.average(f[z], weights=w[z]) for f in (ref, recent)]
        exposure_rows.append(dict(group=group, state=label, allocated_ha=area,
                                  share_of_group_pct=100 * area / w[select].sum(),
                                  all_wheat_coverage_pct=100 * area / published if group == 'All wheat' else '',
                                  pct_1976_2000=a, pct_2001_2021=b, change_pp=b-a))
save('WheatExposure', exposure_rows)

# Balanced annual panel. Rows alternate states within each sowing year.
panel = sorted(read('outputs/Ag2/Analysis/StatePanel.csv'),
               key=lambda r: (int(r['sown']), int(r['code'])))
assert [(int(r['sown']), int(r['code'])) for r in panel] == [(t, s) for t in YEARS for s in range(1, 6)]


def column(k):
    return np.array([float(r[k]) for r in panel]).reshape(21, 5)


hectares = column('reported_ha')
assert np.allclose(hectares[-2], [areas[i] for i in range(1, 6)])
Y = column('tonnes') / hectares
assert np.allclose(Y, column('yield_t_ha'), rtol=1e-10)
terms = {'X': 'AprOct', 'D': 'dry', 'H': 'hot', 'MayOct': 'MayOct', 'AprSep': 'AprSep',
         'Quartiles': 'AprOct75', '15 and 85': 'AprOct85'}
Z = {k: season[tag][30:].astype(float) @ state_shares for k, tag in terms.items()}
assert np.allclose(Z['X'], column('hotdry_share'), rtol=1e-10, atol=1e-10)
assert np.allclose(Z['X'] * wstate.sum(0), column('exposed_area'), rtol=1e-10)
for j, name in enumerate(SHORT):
    Z[name] = Z['X'] * (np.arange(5) == j)


def twfe(keys, mode='OLS', omit_state=None, omit_year=None):
    yr, state = np.meshgrid(YEARS, np.arange(1, 6), indexing='ij')
    k = np.ones_like(state, dtype=bool)
    if omit_state is not None:
        k &= state != omit_state
    if omit_year is not None:
        k &= yr != omit_year
    yr, state = yr[k], state[k]
    yy = Y[k]
    state_fe = state[:, None] == np.unique(state)
    year_fe = yr[:, None] == np.unique(yr)[1:]
    base = np.column_stack([state_fe, year_fe]).astype(float)
    if mode == 'trend':
        base = np.column_stack([base, state_fe[:, 1:] * (yr - yr.mean())[:, None] / 10])
    a = np.sqrt(hectares[k]/hectares[k].mean()) if mode == 'WLS' else np.ones(len(yy))
    base *= a[:, None]
    x = np.column_stack([base] + [Z[tag][k] * a for tag in keys])
    y = yy * a
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    n, p = x.shape
    assert rank == p
    err = y - x @ beta
    null = y - base @ np.linalg.lstsq(base, y, rcond=None)[0]
    within = 1 - (err @ err) / (null @ null)
    # CR1 clusters the contributions of all observed states within each sowing year.
    groups = np.unique(yr)
    g = len(groups)
    scores = np.stack([x[yr == t].T @ err[yr == t] for t in groups])
    bread = np.linalg.inv(x.T @ x)
    covariance = (g/(g-1)) * ((n-1)/(n-p)) * bread @ scores.T @ scores @ bread
    se = np.sqrt(np.maximum(0, np.diag(covariance)))
    j = len(keys)
    return beta[-j:] / 10, se[-j:] / 10, within, n, p, g


specs = [('Primary', ['X'], 'OLS'),
         ('State trends', ['X'], 'trend'),
         ('Area WLS', ['X'], 'WLS'),
         ('MayOct', ['MayOct'], 'OLS'),
         ('AprSep', ['AprSep'], 'OLS'),
         ('Quartiles', ['Quartiles'], 'OLS'),
         ('15 and 85', ['15 and 85'], 'OLS'),
         ('D', ['D'], 'OLS'), ('H', ['H'], 'OLS'),
         ('X+D', ['X', 'D'], 'OLS'), ('X+D+H', ['X', 'D', 'H'], 'OLS'),
         ('D+H', ['D', 'H'], 'OLS'), ('State slopes', list(SHORT), 'OLS')]
summary, detail = [], []
for name, keys, mode in specs:
    b, s, r2, n, p, g = twfe(keys, mode)
    assert g == 21 and n == 105
    for j, key in enumerate(keys):
        row = dict(spec=name, term=key, slope10=b[j], slope10_lo=b[j]-T20*s[j],
                   slope10_hi=b[j]+T20*s[j], within_R2=r2, se10=s[j], n=n,
                   clusters=g, parameters=p)
        detail.append(row)
        if j == 0:
            main = row.copy()
            if name == 'State slopes':
                main.update(term='X by state', slope10='', slope10_lo='', slope10_hi='', se10='')
            summary.append(main)
save('YieldModels', summary)
save('YieldTerms', detail)
jack = []
for state in range(1, 6):
    b, _, r2, n, _, _ = twfe(['X'], omit_state=state)
    jack.append(dict(omission='state', label=NAMES[state-1], n=n, slope10=b[0], within_R2=r2))
for t in YEARS:
    b, _, r2, n, _, _ = twfe(['X'], omit_year=t)
    jack.append(dict(omission='year', label=t, n=n, slope10=b[0], within_R2=r2))
save('YieldOmissions', jack)
demean = lambda x: x - x.mean(0) - x.mean(1)[:, None] + x.mean()
corr = [dict(first=a, second=b, correlation=np.corrcoef(demean(Z[a]).ravel(), demean(Z[b]).ravel())[0, 1])
        for a, b in [('X', 'D'), ('X', 'H'), ('D', 'H')]]
save('YieldCorrelations', corr)

# SA4 checks are descriptive, with only four years on a common boundary vintage.
raw = [r for r in read('outputs/Ag/Analysis/Risk/Wheat_SA4.csv')
       if int(r['asgs']) == 2016 and 2016 <= int(r['sown']) <= 2019]


def sa4(drop=None, interact=False, flag=False, cutoff=10000, weight=False):
    rows = [r for r in raw if int(r['sown']) != drop and float(r['ha']) >= cutoff
            and (not flag or int(r['quality']) == 1)]
    counts = Counter(r['unit'] for r in rows)
    rows = [r for r in rows if counts[r['unit']] > 1]
    unit = np.array([int(r['unit']) for r in rows])
    yr = np.array([int(r['sown']) for r in rows])
    assert len(set(zip(unit, yr))) == len(rows)
    group = yr + (unit // 100)*10000 if interact else yr
    h = np.array([float(r['ha']) for r in rows])
    z = np.array([float(r['AprOct']) for r in rows])
    y = np.array([float(r['tonnes']) for r in rows]) / h
    assert np.allclose(y, [float(r['yield_ha']) for r in rows])
    controls = np.column_stack([unit[:, None] == np.unique(unit),
                                 group[:, None] == np.unique(group)]).astype(float)
    variables = np.column_stack([z, y])
    if weight:
        controls *= np.sqrt(h)[:, None]
        variables *= np.sqrt(h)[:, None]
    x, y0 = (variables - controls @ np.linalg.lstsq(controls, variables, rcond=None)[0]).T
    beta = x @ y0 / (x @ x)
    e = y0 - x * beta
    return dict(area_cutoff_ha=cutoff, exclude_flagged=int(flag), weight_by_reported_ha=int(weight),
                state_year_effect=int(interact), omit_sowing_year=drop or '', n_SA4=len(set(unit)),
                n_obs=len(rows), n_flagged=sum(1-int(r['quality']) for r in rows),
                slope_t_ha_per_10pp=beta/10, within_R2=1 - e @ e / (y0 @ y0))


regional = []
for interact in (False, True):
    regional += [sa4(drop=t, interact=interact) for t in (None, 2016, 2017, 2018, 2019)]
    regional += [sa4(interact=interact, flag=True), sa4(interact=interact, cutoff=5000),
                 sa4(interact=interact, cutoff=20000), sa4(interact=interact, weight=True)]
assert regional[0]['n_SA4'] == 21 and regional[0]['n_obs'] == 84
save('SA4Check', regional)
print('Wheat checks passed. State-years:', len(panel), 'SA4-years:', regional[0]['n_obs'])
print('Primary slope in tonnes per hectare per 10 percentage points:', summary[0]['slope10'])
