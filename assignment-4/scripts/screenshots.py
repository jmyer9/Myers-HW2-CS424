"""Screenshots for the README. Needs `pip install playwright` and `playwright install chromium`.
Run from the assignment-4 folder:  python scripts/screenshots.py
Each finding screenshot opens app/index.html?preset=N, the same presets that are in the interface's Preset menu.
"""
from pathlib import Path
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
SHOTS = [("final_overview", "", None), ("f1_weekday_day_vs_evening", "?preset=1", None),
         ("f1_weekend_vs_weekday", "?preset=2", None), ("f1_minibike_A_vs_rest", "?preset=3", None),
         ("f2_cars_barrier_vs_A", "?preset=4", None), ("f3_peds_closed_vs_outside", "?preset=5", None),
         ("unresolved_crew", "?preset=6", None)]
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8431"], cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
errors = []
verdicts = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=1.5)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        for name, q, _ in SHOTS:
            pg.goto(f"http://localhost:8431/app/index.html{q}")
            pg.wait_for_timeout(400)
            pg.screenshot(path=FIG / f"{name}.png", full_page=True)
            if q:
                verdicts.append(f"== {name} ({q})\n" + pg.inner_text("#cmp-text") + "\n")
        # close-ups for the before/after section
        pg.goto("http://localhost:8431/app/index.html?preset=2")
        pg.wait_for_timeout(400)
        pg.locator(".top .card").nth(0).screenshot(path=FIG / "after_grid.png")
        pg.locator(".top .card").nth(1).screenshot(path=FIG / "after_compare.png")
        b.close()
finally:
    srv.terminate()
(FIG / "preset_comparisons.txt").write_text("\n".join(verdicts))
print("errors:", errors or "none")
