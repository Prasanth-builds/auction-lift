# Did the ad cause the booking?

**Hold the rollout.** The exposed group booked 7.88 percentage points more often than controls. That comparison quietly drops treatment riders who never saw an ad. Frequent riders have more opportunities to see one and a higher chance of booking anyway.

| Seven-day booking gap | Experimental run | Zero-effect replay |
|---|---:|---:|
| Exposed vs control | +7.880 pp | +6.737 pp |
| All assigned vs control | +0.394 pp | −0.125 pp |
| Adjusted for prior activity | +0.498 pp | −0.021 pp |

The adjusted 95% interval spans −0.041 to +1.037 pp. A small positive effect remains plausible. Blocking launch here assumes the business needs evidence of positive lift. The campaign also generated a 3.93% click-through rate, which answers a different question.

## Reproduce

Use Python 3.12 from this folder.

```sh
python -m pip install -r requirements.txt
python -m unittest
python run.py
```

Read [the cohort query](cohort.sql) first. The assignment ledger preserves all 80,000 synthetic riders. Replayed events collapse by ID before aggregation. Day 8 covers two days of ingestion delay for events through day 6. Moving the cutoff to day 6 simulates premature reporting.

[The simulator](run.py) varies intent across riders. Exposure adds 1.2 percentage points to booking probability only for those reached. This toy model draws counts over one window. It cannot establish event ordering or support click attribution. The zero-effect replay turns off that parameter while preserving the exposure mechanism.

CUPED subtracts the pooled slope times centered pre-period activity from each rider outcome. The interval uses independent rider-level variances and a normal approximation. Randomization and identical logging across arms matter. A shared supply constraint could break independence. For a marketplace rollout, investigate geographic spillovers and consider randomized time blocks.

[Reproduced output](results.txt) · Synthetic data only
