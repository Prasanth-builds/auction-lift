"""Simulate a seven-day randomized campaign and reconcile the event stream."""
import sqlite3
from pathlib import Path
import numpy as np
from scipy.stats import binomtest


def simulate(n=80000, seed=27, lift=.012):
    rng = np.random.default_rng(seed)
    arm = rng.integers(2, size=n)
    intent = rng.beta(1, 3, n)
    prior = rng.binomial(10, intent)
    views = arm * rng.poisson(3*intent)
    clicks = rng.binomial(views, .025 + .04*intent)
    booked = rng.binomial(1, .04 + .65*intent + lift*(views > 0))
    db = sqlite3.connect(':memory:')
    db.executescript("""
        CREATE TABLE assignments(rider INTEGER PRIMARY KEY, arm INTEGER, prior INTEGER);
        CREATE TABLE events(event_id INTEGER, rider INTEGER, kind TEXT, day INTEGER, received INTEGER);
    """)
    db.executemany('INSERT INTO assignments VALUES(?,?,?)',
                   zip(range(n), arm.tolist(), prior.tolist()))
    events = []
    for kind, counts in [('view', views), ('click', clicks), ('booking', booked)]:
        for rider in np.repeat(np.arange(n), counts).tolist():
            day = int(rng.integers(7))
            events.append((len(events), rider, kind, day, day+int(rng.integers(3))))
    db.executemany('INSERT INTO events VALUES(?,?,?,?,?)', events + events[::17])
    return db


def cohort(db, as_of=8):
    query = Path(__file__).with_name('cohort.sql').read_text()
    return np.array(db.execute(query, {'as_of': as_of}).fetchall()).T


def estimate(y, arm):
    a, b = (y[arm == i] for i in (0, 1))
    delta = b.mean()-a.mean()
    se = np.sqrt(a.var(ddof=1)/len(a) + b.var(ddof=1)/len(b))
    return np.array([delta, delta-1.96*se, delta+1.96*se])*100


def analyze(data):
    _, arm, prior, views, clicks, y = data
    if binomtest(int(arm.sum()), len(y)).pvalue < .001:
        raise ValueError('Unexpected split. Check the assignment ledger.')
    if np.any((arm == 0) & (views > 0)) or np.any(clicks > views):
        raise ValueError('Exposure contract failed')
    theta = np.linalg.lstsq(np.column_stack([np.ones(len(y)), prior]), y, rcond=None)[0][1]
    adjusted = y - theta*(prior-prior.mean())
    return {'Assigned': estimate(y, arm), 'CUPED': estimate(adjusted, arm),
            'Exposed vs control (biased)': estimate(y[(views>0)|(arm==0)], arm[(views>0)|(arm==0)])}


if __name__ == '__main__':
    db = simulate()
    data = cohort(db)
    print('Views, clicks, CTR', data[3].sum(), data[4].sum(), data[4].sum()/data[3].sum())
    print('Booking difference in percentage points and 95% interval')
    for label, values in analyze(data).items():
        print(label, values.round(3))
    # Negative control. Selection bias persists even when the effect is zero.
    print('Zero effect simulation')
    for label, values in analyze(cohort(simulate(lift=0))).items():
        print(label, values.round(3))
