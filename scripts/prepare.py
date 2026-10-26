from pathlib import Path
import json
import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT.parent / "HW1" / "data"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

MODE_GROUP = {
    "pedestrian": "pedestrian",
    "car": "car_van", "van_truck": "car_van",
    "construction_vehicle": "construction",
    "bicycle": "pedal", "e_bike": "pedal", "kick_scooter": "pedal",
    "e_scooter": "e_scooter",
    "moped": "gas_small", "minibike": "gas_small", "motorcycle": "gas_small",
    "other": "other",
    "none": "none",
}
SMALL_MOTOR = {"e_scooter", "moped", "minibike", "motorcycle"}

SLOT_ORDER = ["08:00", "15:00", "18:30", "21:00"]
LOC_NAME = {"A": "A inside closure", "B": "B barrier", "C": "C outside"}


def to_min(t: str) -> int:
    h, m = t.strip().split(":")
    return int(h) * 60 + int(m)


def slot_for(start: str) -> str:
    m = to_min(start)
    return min(SLOT_ORDER, key=lambda s: abs(to_min(s) - m))


s = pd.read_csv(RAW / "sessions.csv", dtype=str, keep_default_na=False)
s["temp_f"] = s["temp_f"].astype(int)
s["equipment_count"] = s["equipment_count"].astype(int)
s["start_time"] = s["start_time"].str.zfill(5)
s["end_time"] = s["end_time"].str.zfill(5)
s["slot"] = s["start_time"].map(slot_for)
s["late_min"] = s.apply(lambda r: to_min(r.start_time) - to_min(r.slot), axis=1)
s["is_pilot"] = s["session_id"].eq("P1")
s["location_name"] = s["location"].map(LOC_NAME)
s["cell"] = s["location"] + " " + s["day_type"] + " " + s["slot"]
s["daylight"] = s["slot"].ne("21:00")
s["special_day"] = s["notes"].str.contains("no school|PD day", case=False)

e = pd.read_csv(RAW / "events.csv", dtype=str, keep_default_na=False)
e["count"] = e["count"].astype(int)
e = e.merge(s[["session_id", "start_time"]], on="session_id", how="left")
assert e["start_time"].notna().all(), "event with unknown session_id"
e["minute"] = e["time"].map(to_min) - e["start_time"].map(to_min)
assert e["minute"].between(0, 14).all(), "event outside its 15-min window"
e = e.drop(columns="start_time")

none = e["mode"].eq("none")
for col in ["direction", "path", "purpose", "children_present"]:
    e.loc[none, col] = ""
e["is_empty_minute"] = none

e["is_repeat"] = e["notes"].str.contains(r"same group as|riding laps", case=False)
e["repeat_of"] = e["notes"].str.extract(r"same group as (\d{1,2}:\d{2})", expand=False).fillna("")

pilot = e["session_id"].eq("P1")
e.loc[pilot & e["mode"].eq("other"), "notes"] = "scooter, type unclear (pilot)"
scrub = {r"\bgirls?'?": "person", r"\bguy\b": "person", r"\bman\b": "person",
         r"\bmom\b": "adult", r"\bdad\b": "adult", r"\bparents\b": "adults",
         r" - age not recorded": ""}
for pat, rep in scrub.items():
    e.loc[pilot, "notes"] = e.loc[pilot, "notes"].str.replace(pat, rep, regex=True, case=False)
e.loc[pilot, "notes"] = e.loc[pilot, "notes"].str.replace(r"^2 person$", "2 people", regex=True)

e["mode_group"] = e["mode"].map(MODE_GROUP)
assert e["mode_group"].notna().all(), "unmapped mode"
e["small_motor"] = e["mode"].isin(SMALL_MOTOR)
e["direction_known"] = e["direction"].isin(["E", "W"])
e["in_roadway"] = e["path"].isin(["roadway", "both"])
e["flag_u_turn"] = e["notes"].str.contains("U-turn", case=False)
e["flag_cut_through"] = e["notes"].str.contains("cut through", case=False)
e["unique_count"] = e["count"].where(~e["is_repeat"], 0)

e = e.merge(s[["session_id", "location", "day_type", "slot", "crew_active",
               "equipment_count", "weather", "is_pilot"]], on="session_id")
e = e.sort_values(["session_id", "minute"], kind="stable").reset_index(drop=True)
e.insert(0, "event_id", range(1, len(e) + 1))

real = e[~e["is_empty_minute"]]
groups = ["pedestrian", "car_van", "pedal", "e_scooter", "gas_small", "construction", "other"]
summ = (real.pivot_table(index="session_id", columns="mode_group", values="count",
                         aggfunc="sum", fill_value=0)
        .reindex(columns=groups, fill_value=0).add_prefix("n_"))
summ["n_total"] = real.groupby("session_id")["count"].sum()
summ["n_small_motor"] = real[real.small_motor].groupby("session_id")["count"].sum()
summ["n_small_motor_unique"] = real[real.small_motor].groupby("session_id")["unique_count"].sum()
summ["empty_minutes"] = e[e.is_empty_minute].groupby("session_id").size()
peds = real[real["mode"].eq("pedestrian")]
summ["ped_roadway_share"] = (peds[peds.in_roadway].groupby("session_id")["count"].sum()
                             / peds.groupby("session_id")["count"].sum())
cars = real[real["mode"].isin(["car", "van_truck"])]
summ["car_through_share"] = (cars[cars.purpose.eq("through")].groupby("session_id")["count"].sum()
                             / cars.groupby("session_id")["count"].sum())
summ["n_east"] = real[real.direction.eq("E")].groupby("session_id")["count"].sum()
summ["n_west"] = real[real.direction.eq("W")].groupby("session_id")["count"].sum()
summ["n_dir_unknown"] = real[real.direction.eq("unknown")].groupby("session_id")["count"].sum()
summ = summ.fillna({c: 0 for c in summ.columns if c.startswith("n_") or c == "empty_minutes"})
summ = s.set_index("session_id").join(summ).reset_index()
int_cols = [c for c in summ.columns if c.startswith("n_")] + ["empty_minutes"]
summ[int_cols] = summ[int_cols].astype(int)

s.to_csv(OUT / "sessions_clean.csv", index=False)
e.to_csv(OUT / "events_clean.csv", index=False)
summ.to_csv(OUT / "session_summary.csv", index=False)

viz_dir = ROOT / "viz"
viz_dir.mkdir(exist_ok=True)
payload = {
    "sessions": json.loads(summ.to_json(orient="records")),
    "events": json.loads(e[["event_id", "session_id", "time", "minute", "mode", "mode_group",
                            "count", "direction", "path", "children_present", "purpose",
                            "notes", "is_empty_minute", "is_repeat", "small_motor"]]
                         .to_json(orient="records")),
}
(viz_dir / "data.js").write_text("window.TRAFFIC = " + json.dumps(payload) + ";\n")

print(f"sessions: {len(s)}  events: {len(e)}  empty minutes: {int(e.is_empty_minute.sum())}")
print(f"units observed: {real['count'].sum()}  repeat-sighting rows: {int(e.is_repeat.sum())} "
      f"({int(real.loc[real.is_repeat, 'count'].sum())} units)")
print("unknown direction (non-empty rows):", int((real.direction == 'unknown').sum()))
print("sessions per location:", s.location.value_counts().to_dict())
print("sessions per slot x day_type:\n", pd.crosstab(s.slot, s.day_type))
