import matplotlib as mpl

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#8a8984"
GRID = "#e6e5e1"

GROUP_COLOR = {
    "car_van": "#2a78d6",
    "gas_small": "#eb6834",
    "pedestrian": "#1baf7a",
    "e_scooter": "#eda100",
    "pedal": "#e87ba4",
    "construction": "#8a8984",
    "other": "#b9b8b2",
}
GROUP_LABEL = {
    "car_van": "Car / van",
    "gas_small": "Minibike / moped / motorcycle",
    "pedestrian": "Pedestrian",
    "e_scooter": "E-scooter",
    "pedal": "Bike / e-bike / kick scooter",
    "construction": "Construction vehicle",
    "other": "Other",
}
GROUP_ORDER = ["car_van", "gas_small", "pedestrian", "e_scooter", "pedal", "construction", "other"]
LOC_COLOR = {"A": "#2a78d6", "B": "#eb6834", "C": "#1baf7a"}
SLOTS = ["08:00", "15:00", "18:30", "21:00"]
SLOT_LABEL = {"08:00": "8 am", "15:00": "3 pm", "18:30": "6:30 pm", "21:00": "9 pm"}


def apply():
    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "axes.titlecolor": INK,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.labelsize": 9.5, "xtick.color": INK2, "ytick.color": INK2,
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "legend.fontsize": 8.5,
        "font.family": "DejaVu Sans", "savefig.dpi": 160, "savefig.bbox": "tight",
    })
