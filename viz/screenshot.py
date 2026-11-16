"""Screenshots of the two versions for the report. Needs `pip install playwright` and `playwright install chromium`.
Run from the HW3 folder:  python viz/screenshot.py
"""
from pathlib import Path
import subprocess
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

server = subprocess.Popen(["python", "-m", "http.server", "8424"], cwd=ROOT,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)

        pg.goto("http://localhost:8424/viz/static.html")
        pg.screenshot(path=FIG / "static_version.png", full_page=True)

        pg.goto("http://localhost:8424/viz/interactive.html")
        pg.screenshot(path=FIG / "interactive_default.png", full_page=True)

        # gas only, unique groups, weekend row at A selected
        pg.click("#groups button[data-v=gas]")
        pg.click("#count button[data-v=unique]")
        pg.click("text=A inside >> nth=1")
        pg.screenshot(path=FIG / "interactive_selection.png", full_page=True)
        b.close()
finally:
    server.terminate()
print("saved screenshots to", FIG)
