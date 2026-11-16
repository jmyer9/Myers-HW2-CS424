"""Analysis for the HW3 study. Run from the HW3 folder:  python analysis/analyze.py

Reads data/results.csv (one row per participant x question, pilots NOT included) and writes:
  figures/res1_accuracy.png       accuracy by task and condition
  figures/res2_time.png           completion time by task and condition, one line per participant
  figures/res3_time_diff.png      interactive minus static time for every participant and task
  figures/res4_order_variant.png  time by block (learning) and by question variant (difficulty)
  figures/results_summary.txt     all the descriptive numbers used in the README

Scoring rules (decided before the study): a timed-out question counts as incorrect and its time is the
120 s limit. Time is reported two ways, on all attempts and on correct answers only.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
COND = ["static", "interactive"]
CCOL = {"static": "#8a8984", "interactive": "#2a78d6"}
TASKS = ["T1", "T2"]
TLAB = {"T1": "T1: count repeat laps in one session", "T2": "T2: compare per-session rates"}

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 9.5,
                     "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "savefig.dpi": 160, "savefig.bbox": "tight", "legend.frameon": False})

df = pd.read_csv(ROOT / "data" / "results.csv")
df = df[df["time_s"].notna()].copy()          # template rows not filled in yet are skipped
if df.empty:
    raise SystemExit("data/results.csv has no filled-in rows yet")
df = df[~df["participant_id"].str.startswith("PILOT")]
df["time_s"] = df["time_s"].astype(float)
df["correct"] = df["correct"].astype(int)
df["timed_out"] = df["timed_out"].astype(int)
df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")
df["n_clicks"] = pd.to_numeric(df["n_clicks"], errors="coerce").fillna(0)

out = []
p = out.append


def desc(x):
    return (f"n={len(x)}  mean={x.mean():.1f}  median={x.median():.1f}  sd={x.std(ddof=1):.1f}  "
            f"min={x.min():.1f}  max={x.max():.1f}")


n_part = df.participant_id.nunique()
p(f"participants: {n_part}   rows: {len(df)}   timed out: {df.timed_out.sum()}")
p(f"started static: {df[(df.block == 1) & (df.condition == 'static')].participant_id.nunique()}   "
  f"started interactive: {df[(df.block == 1) & (df.condition == 'interactive')].participant_id.nunique()}")

p("\n== by condition (both tasks) ==")
for c in COND:
    d = df[df.condition == c]
    p(f"{c:12s} accuracy {d.correct.sum()}/{len(d)} = {d.correct.mean():.0%}   confidence mean {d.confidence.mean():.2f}")
    p(f"{'':12s} time all      {desc(d.time_s)}")
    p(f"{'':12s} time correct  {desc(d[d.correct == 1].time_s)}")

p("\n== by task x condition ==")
for t in TASKS:
    for c in COND:
        d = df[(df.task == t) & (df.condition == c)]
        p(f"{t} {c:12s} acc {d.correct.sum()}/{len(d)} = {d.correct.mean():.0%}   time {desc(d.time_s)}   "
          f"conf {d.confidence.mean():.2f}   clicks mean {d.n_clicks.mean():.1f}")

p("\n== by question variant x condition (checks the variants were about equally hard) ==")
for q in sorted(df.question_id.unique()):
    for c in COND:
        d = df[(df.question_id == q) & (df.condition == c)]
        if len(d):
            p(f"{q} {c:12s} acc {d.correct.sum()}/{len(d)}   median time {d.time_s.median():.1f}")

p("\n== by block (learning effect) ==")
for b in [1, 2]:
    for c in COND:
        d = df[(df.block == b) & (df.condition == c)]
        if len(d):
            p(f"block {b} {c:12s} acc {d.correct.mean():.0%}   median time {d.time_s.median():.1f}")

p("\n== wrong answers ==")
for _, r in df[df.correct == 0].iterrows():
    p(f"{r.participant_id} {r.condition:12s} {r.question_id} answered '{r.answer}' (expected {r.expected})"
      f"{' TIMED OUT' if r.timed_out else ''}")

# paired per participant: interactive minus static, per task
wide = df.pivot_table(index=["participant_id", "task"], columns="condition", values="time_s").dropna()
wide["diff"] = wide["interactive"] - wide["static"]
p("\n== paired time difference (interactive - static), seconds ==")
for t in TASKS:
    d = wide.xs(t, level="task")["diff"]
    p(f"{t}: {desc(d)}   faster with interactive: {(d < 0).sum()}/{len(d)}")
acc_w = df.pivot_table(index="participant_id", columns="condition", values="correct", aggfunc="sum")
p("\n== per participant (correct out of 2, total seconds) ==")
time_w = df.pivot_table(index="participant_id", columns="condition", values="time_s", aggfunc="sum")
for pid in acc_w.index:
    p(f"{pid}  static {acc_w.loc[pid, 'static']}/2 {time_w.loc[pid, 'static']:.0f}s   "
      f"interactive {acc_w.loc[pid, 'interactive']}/2 {time_w.loc[pid, 'interactive']:.0f}s")

(FIG / "results_summary.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))

# ---------- figure 1: accuracy
fig, ax = plt.subplots(figsize=(6.4, 3.4))
w = 0.36
for k, c in enumerate(COND):
    vals, labs = [], []
    for t in TASKS:
        d = df[(df.task == t) & (df.condition == c)]
        vals.append(d.correct.mean()); labs.append(f"{d.correct.sum()}/{len(d)}")
    xs = np.arange(len(TASKS)) + (k - 0.5) * w
    ax.bar(xs, vals, w * 0.92, color=CCOL[c], label=c)
    for x, v, l in zip(xs, vals, labs):
        ax.text(x, v + 0.02, l, ha="center", fontsize=9)
ax.set_xticks(range(len(TASKS)), [TLAB[t] for t in TASKS])
ax.set_ylim(0, 1.12); ax.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
ax.set_ylabel("share answered correctly"); ax.legend(loc="upper right", ncol=2)
ax.set_title("Accuracy by task and version")
fig.savefig(FIG / "res1_accuracy.png"); plt.close(fig)

# ---------- figure 2: time, paired lines
fig, axes = plt.subplots(1, 2, figsize=(8, 3.8), sharey=True)
lim = df.time_s.max() * 1.08
for ax, t in zip(axes, TASKS):
    d = df[df.task == t]
    pids = sorted(d.participant_id.unique())
    off = dict(zip(pids, np.linspace(-0.08, 0.08, len(pids)) if len(pids) > 1 else [0]))
    for pid, g in d.groupby("participant_id"):
        g = g.set_index("condition").reindex(COND)
        ax.plot([0 + off[pid], 1 + off[pid]], g.time_s, color="#c9c8c3", lw=1, zorder=1)
    for k, c in enumerate(COND):
        dc = d[d.condition == c]
        ax.scatter(k + dc.participant_id.map(off).values, dc.time_s, s=30, zorder=2,
                   facecolor=[CCOL[c] if ok else "white" for ok in dc.correct], edgecolor=CCOL[c])
        ax.hlines(dc.time_s.median(), k - 0.22, k + 0.22, color="#0b0b0b", lw=2, zorder=3)
    ax.set_xticks([0, 1], COND); ax.set_xlim(-0.5, 1.5); ax.set_ylim(0, lim)
    ax.set_title(TLAB[t], fontsize=10)
axes[0].set_ylabel("completion time (s)")
fig.suptitle("Completion time. Lines join the same participant, black bar = median, hollow = wrong answer",
             fontsize=9.5, x=0.02, ha="left", y=1.02)
fig.savefig(FIG / "res2_time.png"); plt.close(fig)

# ---------- figure 3: per-participant difference
fig, axes = plt.subplots(1, 2, figsize=(8, 3.6), sharex=True)
for ax, t in zip(axes, TASKS):
    d = wide.xs(t, level="task")["diff"].sort_values()
    ax.barh(range(len(d)), d.values, color=["#2a78d6" if v < 0 else "#8a8984" for v in d.values])
    ax.set_yticks(range(len(d)), d.index); ax.axvline(0, color="#0b0b0b", lw=0.8)
    ax.set_title(TLAB[t], fontsize=10); ax.set_xlabel("interactive minus static (s)\n<- faster with interactive")
fig.savefig(FIG / "res3_time_diff.png"); plt.close(fig)

# ---------- figure 4: order and variant checks
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), sharey=True)
for k, c in enumerate(COND):
    for ax, key, cats in [(axes[0], "block", [1, 2]), (axes[1], "variant", ["a", "b"])]:
        meds = [df[(df[key] == v) & (df.condition == c)].time_s.median() for v in cats]
        ax.bar(np.arange(2) + (k - 0.5) * 0.36, meds, 0.33, color=CCOL[c], label=c)
axes[0].set_xticks([0, 1], ["used first", "used second"]); axes[0].set_title("Median time by order", fontsize=10)
axes[1].set_xticks([0, 1], ["variant a (S16, A vs C)", "variant b (S17, 3pm vs 9pm)"])
axes[1].set_title("Median time by question variant", fontsize=10)
axes[0].set_ylabel("median time (s)"); axes[0].legend()
fig.savefig(FIG / "res4_order_variant.png"); plt.close(fig)
print("figures written to", FIG)
