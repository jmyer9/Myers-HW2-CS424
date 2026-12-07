"""Reproduces every number quoted in the Task 2 findings. Run from assignment-4:  python scripts/findings.py
Writes figures/findings_numbers.txt. The Group 1 vs Group 2 bootstrap numbers come from the interface itself
(scripts/screenshots.py saves them to figures/preset_comparisons.txt), so they match what you see on screen.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
s = pd.read_csv(ROOT / "data" / "session_summary.csv")
e = pd.read_csv(ROOT / "data" / "events_clean.csv", keep_default_na=False)
r = e[e.is_empty_minute.astype(str) != "True"].copy()
r["count"] = r["count"].astype(int)
r["unique_count"] = r["unique_count"].astype(int)
S = s.set_index("session_id")[["location", "day_type", "slot", "crew_active", "barriers", "notes"]]
out = []
p = out.append


def boot_share(groups, rng, n=5000):
    """bootstrap over sessions of a pooled share (sum of yes / sum of all) for one group of sessions"""
    yes, tot = groups
    idx = rng.integers(0, len(yes), size=(n, len(yes)))
    return np.quantile(yes[idx].sum(1) / tot[idx].sum(1), [0.05, 0.95])


rng = np.random.default_rng(424)

p("== F1 minibike/moped/motorcycle per session (passes / unique groups) ==")
g = r[r.mode_group == "gas_small"]
t = S.join(g.groupby("session_id").agg(p=("count", "sum"), u=("unique_count", "sum"))).fillna({"p": 0, "u": 0})
t["evening"] = t.slot.isin(["18:30", "21:00"])
for (loc, day, ev), d in t.groupby(["location", "day_type", "evening"]):
    p(f"{loc} {day:8s} {'evening' if ev else 'daytime'}: n={len(d)}  passes/session={d.p.mean():.2f}  "
      f"unique/session={d.u.mean():.2f}  per session={d.p.astype(int).tolist()}")
p("by mode and location: " + str(g.groupby(["location", "mode"])["count"].sum().to_dict()))
for m in ["minibike", "motorcycle", "moped"]:
    d = g[g["mode"] == m]
    p(f"{m}: purpose {d.groupby('purpose')['count'].sum().to_dict()}  kids present in "
      f"{d[d.children_present == 'Y']['count'].sum()}/{d['count'].sum()}  "
      f"'cut through closure' notes {d[d.notes.str.contains('cut through')]['count'].sum()}")
p(f"repeat-lap passes: {g[g.is_repeat.astype(str) == 'True']['count'].sum()} of {g['count'].sum()}")

p("\n== F2 cars and vans: purpose by location ==")
c = r[r["mode"].isin(["car", "van_truck"])]
p(str(c.groupby(["location", "purpose"])["count"].sum().unstack().fillna(0).astype(int)))
cs = c.assign(th=(c.purpose == "through") * c["count"]).groupby("session_id").agg(th=("th", "sum"), n=("count", "sum"))
cs = cs.join(S)
for loc, d in cs.groupby("location"):
    lo, hi = boot_share((d.th.values, d.n.values), rng)
    p(f"{loc}: through {d.th.sum()}/{d.n.sum()} = {d.th.sum() / d.n.sum():.0%}  90% session-bootstrap {lo:.0%}-{hi:.0%}  "
      f"per session {[(i, round(v, 2)) for i, v in (d.th / d.n).items()]}")
a_np = cs[(cs.location == "A") & (cs.index != "P1")]
p(f"A without the pilot: {a_np.th.sum()}/{a_np.n.sum()} = {a_np.th.sum() / a_np.n.sum():.0%}")
u = c[c.notes.str.contains("U-turn")]
p(f"U-turns: {u['count'].sum()} cars, all at {u.location.unique().tolist()}, sessions {sorted(u.session_id.unique())}")
p("B sessions barriers/notes: " + str(S[S.location == 'B'][['barriers', 'notes']].to_dict('index')))

p("\n== F3 pedestrians in the roadway (roadway or both) ==")
pe = r[r["mode"] == "pedestrian"]
ps = pe.assign(rd=pe.path.isin(["roadway", "both"]) * pe["count"]).groupby("session_id").agg(rd=("rd", "sum"), n=("count", "sum")).join(S)
for loc, d in ps.groupby("location"):
    lo, hi = boot_share((d.rd.values, d.n.values), rng)
    p(f"{loc}: {d.rd.sum()}/{d.n.sum()} = {d.rd.sum() / d.n.sum():.0%}  90% session-bootstrap {lo:.0%}-{hi:.0%}  "
      f"sessions with 0 in roadway: {(d.rd == 0).sum()}/{len(d)}  per session {[(i, round(v, 2)) for i, v in (d.rd / d.n).items()]}")
cp = c.groupby("session_id")["count"].sum().reindex(s.session_id).fillna(0)
p("cars per session by location: " + str(cp.groupby(S.location).mean().round(1).to_dict()))
ped = pe.groupby("session_id")["count"].sum()
p("pedestrians per session by location: " + str(ped.groupby(S.location).mean().round(1).to_dict()))

p("\n== Unresolved: construction crew ==")
p(str(t[t.crew_active == "Y"][["location", "day_type", "slot", "p"]]))
p(f"crew sessions that are weekday daytime: {((t.crew_active == 'Y') & (t.day_type == 'weekday') & ~t.evening).sum()}/4")
p(f"non-crew weekday daytime sessions: {t[(t.crew_active == 'N') & (t.day_type == 'weekday') & ~t.evening].index.tolist()}")

(ROOT / "figures" / "findings_numbers.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
