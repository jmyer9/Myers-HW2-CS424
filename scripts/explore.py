from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import style as st

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
st.apply()

s = pd.read_csv(P / "session_summary.csv", keep_default_na=False)
e = pd.read_csv(P / "events_clean.csv", keep_default_na=False)
real = e[~e.is_empty_minute]
s["slot_i"] = s.slot.map(st.SLOTS.index)
s = s.sort_values(["slot_i", "day_type", "location", "session_id"]).reset_index(drop=True)
s["label"] = s.session_id + "  " + s.location + " " + s.day_type.map({"weekday": "wkdy", "weekend": "wknd"}) + " " + s.slot.map(st.SLOT_LABEL)


def save(fig, name):
    fig.savefig(FIG / name)
    plt.close(fig)
    print("wrote", name)


rows = [(loc, d) for loc in "ABC" for d in ["weekday", "weekend"]]
cov = np.zeros((len(rows), 4), int)
for _, r in s.iterrows():
    cov[rows.index((r.location, r.day_type)), st.SLOTS.index(r.slot)] += 1
fig, ax = plt.subplots(figsize=(6.2, 3.6))
ax.imshow(np.where(cov > 0, cov, np.nan), cmap="Blues", vmin=0, vmax=5, aspect="auto")
for i in range(len(rows)):
    for j in range(4):
        ax.text(j, i, cov[i, j] if cov[i, j] else "×", ha="center", va="center",
                color=st.INK if cov[i, j] < 3 else "white" if cov[i, j] else st.MUTED, fontsize=11)
ax.set_xticks(range(4), [st.SLOT_LABEL[x] for x in st.SLOTS])
ax.set_yticks(range(len(rows)), [f"{l} {d}" for l, d in rows])
ax.grid(False)
ax.set_title("Sessions collected per cell (× = none)")
save(fig, "eda1_coverage.png")

fig, ax = plt.subplots(figsize=(8.5, 6))
left = np.zeros(len(s))
for g in st.GROUP_ORDER:
    v = s[f"n_{g}"].values
    ax.barh(s.label, v, left=left, color=st.GROUP_COLOR[g], label=st.GROUP_LABEL[g],
            edgecolor=st.SURFACE, linewidth=1.2, height=0.75)
    left += v
ax.invert_yaxis()
ax.grid(axis="y", visible=False)
ax.set_xlabel("people + vehicles in the 15-min session")
ax.set_title("Every session, stacked by mode group (sorted by time slot)")
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.45, -0.08))
save(fig, "eda2_volume_by_session.png")

fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8), sharey=True)
for ax, g in zip(axes, ["e_scooter", "gas_small"]):
    for d, mk in [("weekday", "o"), ("weekend", "s")]:
        sub = s[s.day_type == d]
        jitter = (sub.location.map({"A": -0.15, "B": 0, "C": 0.15})) + (0.05 if d == "weekend" else -0.05)
        ax.scatter(sub.slot_i + jitter, sub[f"n_{g}"], s=55, marker=mk,
                   c=sub.location.map(st.LOC_COLOR), edgecolor=st.SURFACE, linewidth=1.5, zorder=3)
    ax.set_xticks(range(4), [st.SLOT_LABEL[x] for x in st.SLOTS])
    ax.set_title(st.GROUP_LABEL[g])
    ax.set_xlim(-0.5, 3.5)
axes[0].set_ylabel("count per session")
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", color=st.LOC_COLOR[l], label=f"Location {l}") for l in "ABC"]
h += [Line2D([], [], marker=m, ls="", color=st.MUTED, label=d) for m, d in [("o", "weekday"), ("s", "weekend")]]
axes[1].legend(handles=h, loc="upper left")
fig.suptitle("“Small motorized” is two different things", x=0.01, y=1.04, ha="left", fontweight="bold")
save(fig, "eda3_small_motor_split.png")

mb = real[real["mode"].isin(["minibike", "moped", "motorcycle"])]
agg = mb.groupby("session_id").agg(passes=("count", "sum"), unique=("unique_count", "sum"))
agg = agg[agg.passes > 0].sort_values("passes", ascending=True)
fig, ax = plt.subplots(figsize=(6, 3.8))
y = np.arange(len(agg))
ax.hlines(y, agg.unique, agg.passes, color=st.GRID, lw=3)
ax.scatter(agg.unique, y, color=st.INK2, s=40, label="unique groups", zorder=3)
ax.scatter(agg.passes, y, color=st.GROUP_COLOR["gas_small"], s=40, label="passes logged", zorder=3)
ax.set_yticks(y, agg.index)
ax.grid(axis="y", visible=False)
ax.set_xlabel("minibikes / mopeds / motorcycles")
ax.set_title("Riders doing laps inflate the count")
ax.legend(loc="lower right")
save(fig, "eda4_laps.png")

fig, ax = plt.subplots(figsize=(6.5, 3.8))
for crew, c in [("N", st.MUTED), ("Y", st.GROUP_COLOR["gas_small"])]:
    sub = s[s.crew_active == crew]
    jit = np.where(sub.day_type == "weekend", 0.12, -0.12) + sub.location.map({"A": -0.05, "B": 0.05, "C": 0.0})
    ax.scatter(sub.slot_i + jit, sub.n_small_motor + (0.25 if crew == "Y" else 0) * sub.location.eq("B"),
               s=30 + sub.n_total * 2, color=c, alpha=0.85, edgecolor=st.SURFACE, linewidth=1.5,
               label=f"crew active = {crew}", zorder=3)
ax.set_xticks(range(4), [st.SLOT_LABEL[x] for x in st.SLOTS])
ax.set_ylabel("small motorized per session")
ax.set_title("Every crew session is a weekday daytime session")
ax.legend(loc="upper left")
fig.text(0.99, -0.02, "dot size = total traffic · left of tick = weekday, right = weekend",
         ha="right", fontsize=7.5, color=st.INK2)
save(fig, "eda5_crew_confound.png")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
peds = real[real["mode"] == "pedestrian"]
pp = peds.pivot_table(index="location", columns="path", values="count", aggfunc="sum", fill_value=0)
pp = pp.reindex(columns=["roadway", "both", "sidewalk"], fill_value=0)
pp = pp.div(pp.sum(axis=1), axis=0)
cars = real[real["mode"].isin(["car", "van_truck"])]
cp = cars.pivot_table(index="location", columns="purpose", values="count", aggfunc="sum", fill_value=0)
cp = cp.reindex(columns=["through", "unclear", "stops_or_parks"], fill_value=0)
cp = cp.div(cp.sum(axis=1), axis=0)
for ax, df, title, cols in [
    (axes[0], pp, "Pedestrian path (share of people)", ["#2a78d6", "#86b6ef", "#e6e5e1"]),
    (axes[1], cp, "Car / van purpose (share of vehicles)", ["#2a78d6", "#c9c8c3", "#eb6834"]),
]:
    left = np.zeros(len(df))
    for c, col in zip(df.columns, cols):
        ax.barh(df.index, df[c], left=left, color=col, edgecolor=st.SURFACE, lw=1.5, label=c)
        for i, (l, v) in enumerate(zip(left, df[c])):
            if v > 0.07:
                ax.text(l + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if col in ("#2a78d6", "#eb6834") else st.INK)
        left += df[c].values
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_title(title)
    ax.grid(False)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1))
save(fig, "eda6_path_purpose.png")

fig, ax = plt.subplots(figsize=(7.5, 5))
d = s.copy()
ax.barh(d.label, d.n_east, color=st.GROUP_COLOR["car_van"], label="East", height=0.7)
ax.barh(d.label, -d.n_west, color=st.GROUP_COLOR["pedestrian"], label="West", height=0.7)
ax.scatter(d.n_east - d.n_west, d.label, marker="|", s=120, color=st.INK, zorder=3, label="net (E − W)")
for i, r in d.iterrows():
    if r.n_dir_unknown:
        ax.text(max(r.n_east, 0) + 1, i, f"+{r.n_dir_unknown} unknown", va="center", fontsize=7, color=st.INK2)
ax.axvline(0, color=st.INK2, lw=0.8)
ax.invert_yaxis()
ax.grid(axis="y", visible=False)
ax.set_xlabel("← westbound      units      eastbound →")
ax.set_title("Direction balance per session")
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1))
save(fig, "eda7_direction.png")

print("\nper-session small-motor mean by location/day:")
print(s.groupby(["location", "day_type"])[["n_small_motor", "n_e_scooter", "n_gas_small"]].mean().round(1))
print("\ncrew vs not:", s.groupby("crew_active")[["n_total", "n_small_motor"]].mean().round(1).to_dict())
print("\nped path shares:\n", pp.round(2))
print("\ncar purpose shares:\n", cp.round(2))
print("\nE/W by location:", s.groupby("location")[["n_east", "n_west", "n_dir_unknown"]].sum().to_dict())
