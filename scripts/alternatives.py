from pathlib import Path
import sys

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd

np.random.seed(424)

sys.path.insert(0, str(Path(__file__).parent))
import style as st

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
st.apply()

s = pd.read_csv(P / "session_summary.csv", keep_default_na=False)
e = pd.read_csv(P / "events_clean.csv", keep_default_na=False)
real = e[~e.is_empty_minute].copy()
s["slot_i"] = s.slot.map(st.SLOTS.index)
s = s.sort_values(["slot_i", "day_type", "location", "session_id"]).reset_index(drop=True)
DAY = {"weekday": "wkdy", "weekend": "wknd"}
ROWS = [(l, d) for l in "ABC" for d in ["weekday", "weekend"]]


def save(fig, name):
    fig.savefig(FIG / name)
    plt.close(fig)
    print("wrote", name)


SHAPES = {"pedestrian": "|", "car": "s", "van_truck": "D", "construction_vehicle": "X",
          "bicycle": "o", "e_bike": "h", "kick_scooter": "+", "e_scooter": "x",
          "moped": "v", "minibike": "^", "motorcycle": ">", "other": "*"}
fig, ax = plt.subplots(figsize=(10, 9))
for i, r in s.iterrows():
    ax.axhline(i, color=st.GRID, lw=6, zorder=0)
    sub = real[real.session_id == r.session_id]
    for _, ev in sub.iterrows():
        dy = {"E": -0.22, "W": 0.22}.get(ev.direction, 0)
        ax.scatter(ev.minute + np.random.uniform(-0.3, 0.3), i + dy, marker=SHAPES[ev["mode"]],
                   s=18 + ev["count"] * 14, color=st.INK, lw=1, zorder=2)
ax.set_yticks(range(len(s)), s.session_id + " " + s.location + " " + s.day_type.map(DAY) + " " +
              s.slot.map(st.SLOT_LABEL))
ax.invert_yaxis()
ax.set_xlabel("minute of session")
ax.set_xlim(-0.6, 14.6)
ax.grid(axis="y", visible=False)
ax.legend(handles=[Line2D([], [], marker=m, ls="", color=st.INK, label=k) for k, m in SHAPES.items()],
          ncol=6, loc="upper center", bbox_to_anchor=(0.5, -0.06))
ax.set_title("Direction 1 · Street strips (all 20 sessions, 12 shapes)")
save(fig, "alt1_street_strips.png")

grid = np.full((len(ROWS), 4), np.nan)
ncell = np.zeros((len(ROWS), 4), int)
crew = np.zeros((len(ROWS), 4), bool)
for (l, d), g in s.groupby(["location", "day_type"]):
    for slot, gg in g.groupby("slot"):
        i, j = ROWS.index((l, d)), st.SLOTS.index(slot)
        grid[i, j] = gg.n_small_motor.mean()
        ncell[i, j] = len(gg)
        crew[i, j] = (gg.crew_active == "Y").any()
fig, ax = plt.subplots(figsize=(6.5, 5))
im = ax.imshow(grid, cmap="Blues", vmin=0, vmax=12, aspect="auto")
for i in range(len(ROWS)):
    for j in range(4):
        if ncell[i, j] == 0:
            ax.plot([j - .5, j + .5], [i - .5, i + .5], color=st.MUTED, lw=0.8)
            ax.plot([j - .5, j + .5], [i + .5, i - .5], color=st.MUTED, lw=0.8)
            continue
        v = grid[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=12, fontweight="bold",
                color="white" if v > 6 else st.INK)
        ax.text(j + .45, i + .4, f"n={ncell[i, j]}", ha="right", va="bottom", fontsize=7,
                color="white" if v > 6 else st.INK2)
        if crew[i, j]:
            ax.text(j - .45, i - .4, "crew", ha="left", va="top", fontsize=7,
                    color="white" if v > 6 else st.GROUP_COLOR["gas_small"], fontweight="bold")
ax.set_xticks(range(4), [st.SLOT_LABEL[x] for x in st.SLOTS])
ax.set_yticks(range(len(ROWS)), [f"{l} {DAY[d]}" for l, d in ROWS])
ax.grid(False)
fig.colorbar(im, ax=ax, shrink=0.7, label="mean small motorized / session")
ax.set_title("Direction 2 · Time slot × day heatmap")
save(fig, "alt2_heatmap.png")


def session_grid(ax, show_split=True, unique=False, title=None):
    for i, (l, d) in enumerate(ROWS):
        for j, slot in enumerate(st.SLOTS):
            ax.add_patch(Rectangle((j, i), 1, 1, fill=False, ec=st.GRID, lw=1))
            g = s[(s.location == l) & (s.day_type == d) & (s.slot == slot)]
            if g.empty:
                ax.text(j + .5, i + .5, "no data", ha="center", va="center", fontsize=7.5,
                        color=st.MUTED, style="italic")
                continue
            w = 0.8 / max(len(g), 3)
            x0 = j + 0.5 - w * len(g) / 2
            for k, (_, r) in enumerate(g.iterrows()):
                gas = r.n_gas_small
                if unique:
                    gas = real[(real.session_id == r.session_id) & (real.mode_group == "gas_small")].unique_count.sum()
                parts = [("e_scooter", r.n_e_scooter), ("gas_small", gas)] if show_split \
                    else [("all", r.n_e_scooter + r.n_gas_small)]
                base = i + 0.9
                for grp, v in parts:
                    h = v / 14 * 0.75
                    ax.add_patch(Rectangle((x0 + k * w + w * .1, base - h), w * .8, h,
                                           color=st.GROUP_COLOR.get(grp, st.INK2), ec=st.SURFACE, lw=1))
                    base -= h
                ax.text(x0 + k * w + w / 2, i + 0.97, r.session_id, ha="center", va="bottom", fontsize=5.5,
                        color=st.GROUP_COLOR["gas_small"] if r.crew_active == "Y" else st.INK2,
                        fontweight="bold" if r.crew_active == "Y" else "normal")
    ax.set_xlim(0, 4)
    ax.set_ylim(len(ROWS), 0)
    ax.set_xticks(np.arange(4) + .5, [st.SLOT_LABEL[x] for x in st.SLOTS])
    ax.set_yticks(np.arange(len(ROWS)) + .5, [f"{l} {DAY[d]}" for l, d in ROWS])
    ax.tick_params(length=0)
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    if title:
        ax.set_title(title)


fig, ax = plt.subplots(figsize=(7.5, 6))
session_grid(ax, title="Direction 3 · One bar per session in the time × day grid")
ax.legend(handles=[Rectangle((0, 0), 1, 1, color=st.GROUP_COLOR[g], label=st.GROUP_LABEL[g])
                   for g in ["e_scooter", "gas_small"]], ncol=2, loc="upper center",
          bbox_to_anchor=(0.5, -0.05))
fig.text(0.01, -0.02, "bar height = count in the session (scale: full cell ≈ 14) · bold orange id = crew active",
         fontsize=7.5, color=st.INK2)
save(fig, "alt3_session_grid.png")

fig, axes = plt.subplots(1, 3, figsize=(12, 3.4), sharey=True)
peds = real[real["mode"] == "pedestrian"]
cars = real[real["mode"].isin(["car", "van_truck"])]
small = real[real.mode_group.isin(["e_scooter", "gas_small", "pedal"])]
spec = [
    (axes[0], peds, "path", ["roadway", "both", "sidewalk"], "Pedestrians: where they walk"),
    (axes[1], small, "path", ["roadway", "both", "sidewalk"], "Bikes & scooters: where they ride"),
    (axes[2], cars, "purpose", ["through", "unclear", "stops_or_parks"], "Cars & vans: why they're there"),
]
cols = ["#2a78d6", "#86b6ef", "#e6e5e1"]
for ax, df, col, order, title in spec:
    t = df.pivot_table(index="location", columns=col, values="count", aggfunc="sum", fill_value=0)
    t = t.reindex(index=list("ABC"), columns=order, fill_value=0)
    n = t.sum(axis=1)
    t = t.div(n, axis=0)
    left = np.zeros(3)
    for c, colr in zip(order, cols):
        ax.barh(range(3), t[c], left=left, color=colr, ec=st.SURFACE, lw=1.5, label=c, height=0.7)
        for i, (lv, v) in enumerate(zip(left, t[c])):
            if v >= 0.08:
                ax.text(lv + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                        color="white" if colr == "#2a78d6" else st.INK)
        left += t[c].values
    ax.set_yticks(range(3), [f"{l}  (n={n[l]})" for l in "ABC"])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.grid(False)
    ax.set_title(title, fontsize=10)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.08), fontsize=7.5)
fig.suptitle("Direction 4 · Location comparison bars", x=0.01, ha="left", y=1.05, fontweight="bold")
save(fig, "alt4_location_bars.png")

fig, ax = plt.subplots(figsize=(7.5, 6))
session_grid(ax, show_split=False, title="Iteration 0 · session grid, small motorized as one number")
save(fig, "iter0_combined.png")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
session_grid(axes[0], unique=False, title="Passes logged")
session_grid(axes[1], unique=True, title="Unique groups (laps removed)")
axes[1].set_yticklabels([])
fig.suptitle("Iteration 1 · split by type, and passes vs. unique riders", x=0.01, ha="left",
             fontweight="bold", y=1.0)
save(fig, "iter1_split_unique.png")
