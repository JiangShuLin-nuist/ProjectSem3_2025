"""Generate report figures that are not produced by the modelling pipeline:
a wiring diagram, a sprint burndown chart and a system data-flow diagram.

    python tools/make_diagrams.py

Writes:
    figures/13_wiring_diagram.png
    figures/14_burndown.png
    figures/15_data_flow.png
"""
from __future__ import annotations

import sys
from datetime import timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_burndown import SPRINT_DAYS, SPRINT_START, TASKS, actual_remaining  # noqa: E402

FIGURES = ROOT / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)


def wiring_diagram() -> Path:
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    ax.set_xlim(0, 12.4)
    ax.set_ylim(0, 6.6)
    ax.axis("off")

    # Raspberry Pi block
    ax.add_patch(FancyBboxPatch((0.5, 1.4), 3.9, 4.3, boxstyle="round,pad=0.05,rounding_size=0.15",
                                facecolor="#e8f5e9", edgecolor="#2e7d32", linewidth=2))
    ax.text(2.45, 5.35, "Raspberry Pi 5", ha="center", va="center", fontsize=15,
            fontweight="bold", color="#1b5e20")
    ax.text(2.45, 5.02, "40-pin GPIO header (physical pin numbers)", ha="center", va="center",
            fontsize=8.5, color="#33691e")

    # three header pins on the right edge of the Pi block
    pi_pins = [
        ("Pin 1   3.3 V", 4.75, "#d32f2f"),
        ("Pin 6   GND", 4.15, "#212121"),
        ("Pin 11  GPIO17", 3.55, "#f57c00"),
    ]
    for label, y, color in pi_pins:
        ax.plot([4.15], [y], marker="o", markersize=11, color=color, zorder=5)
        ax.text(3.95, y, label, ha="right", va="center", fontsize=10.5, fontweight="bold")
    ax.text(2.45, 2.25, "BCM GPIO17 is read through\ngpiozero Button(17, pull_up=False)",
            ha="center", va="center", fontsize=8.5, color="#37474f")
    ax.text(2.45, 1.7, "3.3 V logic, common ground with the module",
            ha="center", va="center", fontsize=8.5, color="#37474f")

    # FC-28 module block
    ax.add_patch(FancyBboxPatch((7.0, 2.5), 3.9, 2.9, boxstyle="round,pad=0.05,rounding_size=0.15",
                                facecolor="#e3f2fd", edgecolor="#1565c0", linewidth=2))
    ax.text(8.95, 5.18, "FC-28 comparator board", ha="center", va="center", fontsize=13,
            fontweight="bold", color="#0d47a1")
    ax.text(8.95, 4.95, "LM393 comparator, blue potentiometer", ha="center", va="center",
            fontsize=8.2, color="#1565c0")
    ax.text(8.95, 4.80, "sets the dry/wet threshold", ha="center", va="center",
            fontsize=8.2, color="#1565c0")

    module_pins = [
        ("VCC", 4.55, "#d32f2f"),
        ("GND", 4.10, "#212121"),
        ("DO", 3.65, "#f57c00"),
        ("AO", 3.20, "#9e9e9e"),
    ]
    for label, y, color in module_pins:
        ax.plot([7.0], [y], marker="o", markersize=10, color=color, zorder=5)
        ax.text(7.22, y, label, ha="left", va="center", fontsize=10.5, fontweight="bold", color=color)

    # wires
    wire_style = dict(linewidth=2.6, solid_capstyle="round", zorder=3)
    ax.plot([4.15, 7.0], [4.75, 4.55], color="#d32f2f", **wire_style)   # 3V3 -> VCC
    ax.plot([4.15, 7.0], [4.15, 4.10], color="#212121", **wire_style)   # GND -> GND
    ax.plot([4.15, 7.0], [3.55, 3.65], color="#f57c00", **wire_style)   # GPIO17 -> DO
    ax.text(5.55, 4.78, "3.3 V", ha="center", va="bottom", fontsize=8.5, color="#d32f2f")
    ax.text(5.55, 4.22, "GND", ha="center", va="bottom", fontsize=8.5, color="#212121")
    ax.text(5.55, 3.62, "Digital output (DO)", ha="center", va="bottom", fontsize=8.5, color="#e65100")

    # AO left open
    ax.plot([7.0, 6.45], [3.20, 3.20], color="#9e9e9e", linewidth=1.6, linestyle="--", zorder=2)
    ax.plot([6.45], [3.20], marker="x", markersize=8, color="#616161")
    ax.text(6.3, 3.02, "NC", ha="center", va="top", fontsize=8.5, color="#616161")

    # soil probe below the module
    ax.add_patch(Rectangle((8.55, 1.55), 0.8, 0.45, facecolor="#f5f5f5", edgecolor="#424242"))
    ax.text(8.95, 1.77, "probe", ha="center", va="center", fontsize=8, color="#212121")
    ax.add_patch(Rectangle((8.62, 0.55), 0.18, 1.0, facecolor="#9e9e9e", edgecolor="#616161"))
    ax.add_patch(Rectangle((9.10, 0.55), 0.18, 1.0, facecolor="#9e9e9e", edgecolor="#616161"))
    ax.plot([8.95, 8.95], [2.5, 2.0], color="#6d4c41", linewidth=2)
    ax.plot([8.95, 8.95], [2.0, 1.9], color="#6d4c41", linewidth=2)
    ax.text(9.45, 1.45, "FC-28 soil probe\n(two prongs in the pot)", ha="left", va="center",
            fontsize=8.2, color="#37474f")

    # notes
    ax.text(0.6, 0.72, "On this board:\nwet  -> DO LOW  (0)\ndry  -> DO HIGH (1)", ha="left",
            va="center", fontsize=8.5, color="#1b5e20",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f1f8e9", edgecolor="#aed581"))
    ax.text(4.6, 0.72, "3.3 V logic, common ground with the module.",
            ha="left", va="center", fontsize=8.5, color="#37474f")
    ax.text(7.2, 2.78, "AO is analog and is not connected (no ADC).",
            ha="left", va="center", fontsize=8.0, color="#546e7a")
    ax.text(6.2, 6.15, "FC-28 soil moisture sensor connected to Raspberry Pi 5",
            ha="center", va="center", fontsize=16, fontweight="bold", color="#263238")

    out = FIGURES / "13_wiring_diagram.png"
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[figure] {out}")
    return out


def burndown_chart() -> Path:
    total = sum(task[4] for task in TASKS)
    days = list(range(1, SPRINT_DAYS + 1))
    dates = [SPRINT_START + timedelta(days=day - 1) for day in days]
    estimated = [round(total * (1 - (day - 1) / (SPRINT_DAYS - 1)), 2) for day in days]
    actual = [actual_remaining(day) for day in days]

    plt.rcParams.update({"axes.grid": True, "grid.alpha": 0.25, "grid.linestyle": "--"})
    fig, ax = plt.subplots(figsize=(9.6, 4.4))
    ax.plot(dates, estimated, color="#6b7280", linestyle="--", marker="o", markersize=4,
            label="Estimated remaining (ideal)")
    ax.plot(dates, actual, color="#1565c0", linewidth=2.2, marker="o", markersize=5,
            label="Actual remaining (estimate-based)")
    ax.set_ylim(0, total + 3)
    ax.set_xlabel("Sprint date (2026)")
    ax.set_ylabel("Remaining work (hours)")
    ax.set_title("Sprint 1 burndown: estimated versus actual remaining hours", fontweight="bold")
    for x, y in zip(dates, actual):
        ax.annotate(f"{y:g}", (x, y), textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=7.5, color="#1565c0")
    ax.legend(loc="upper right")
    ax.text(0.01, -0.28, "Actual remaining = sum of estimated hours of backlog items not yet completed.",
            transform=ax.transAxes, fontsize=8.5, color="#555555")
    import matplotlib.dates as mdates

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.autofmt_xdate()
    out = FIGURES / "14_burndown.png"
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[figure] {out}")
    return out


def _flow_box(ax, x, y, w, h, title, detail="", fc="#e3f2fd", ec="#1565c0", ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.10",
                                facecolor=fc, edgecolor=ec, linewidth=1.5, linestyle=ls, zorder=2))
    if detail:
        ax.text(x + w / 2, y + h * 0.70, title, ha="center", va="center", fontsize=9.6,
                fontweight="bold", color="#212121", zorder=3)
        ax.text(x + w / 2, y + h * 0.30, detail, ha="center", va="center", fontsize=7.7,
                color="#455a64", zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=9.6,
                fontweight="bold", color="#212121", zorder=3)


def _arrow(ax, start, end, color="#455a64"):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12,
                                 linewidth=1.6, color=color, shrinkA=0, shrinkB=0, zorder=4))


def data_flow_diagram() -> Path:
    fig, ax = plt.subplots(figsize=(15.6, 8.5))
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 8.5)
    ax.axis("off")

    ax.text(7.8, 8.28, "System data flow: hardware validation path and modelling pipeline",
            ha="center", va="center", fontsize=15, fontweight="bold", color="#263238")

    # ------------------------------------------------------ hardware lane
    ax.add_patch(FancyBboxPatch((0.35, 6.55), 14.9, 1.45,
                                boxstyle="round,pad=0.03,rounding_size=0.12",
                                facecolor="#f1f8e9", edgecolor="#7cb342", linewidth=1.4,
                                linestyle="--", zorder=1))
    ax.text(0.55, 7.82, "Raspberry Pi hardware validation path (not used to train the final models)",
            ha="left", va="center", fontsize=9.2, color="#33691e")
    _flow_box(ax, 0.6, 6.72, 2.55, 0.85, "FC-28 soil probe", "DO on GPIO17\nwet = 0, dry = 1",
              fc="#e8f5e9", ec="#2e7d32")
    _flow_box(ax, 3.6, 6.72, 2.95, 0.85, "Raspberry Pi 5", "sensor_logger.py\n--digital-soil",
              fc="#e8f5e9", ec="#2e7d32")
    _flow_box(ax, 7.0, 6.72, 2.85, 0.85, "pi_collected.csv", "dry 0 / wet 100\nhardware evidence only",
              fc="#e8f5e9", ec="#2e7d32")
    _arrow(ax, (3.17, 7.145), (3.58, 7.145), "#2e7d32")
    _arrow(ax, (6.57, 7.145), (6.98, 7.145), "#2e7d32")
    ax.text(10.25, 7.14, "No temperature or humidity values come\nfrom this path; the four photographs are\nstored in figures/hardware/.",
            ha="left", va="center", fontsize=8.2, color="#33691e")

    # --------------------------------------------------------- data lane
    _flow_box(ax, 0.6, 4.85, 2.55, 1.0, "COSMOS-UK API",
              "Alice Holt (ALIC1)\n2025-05-01 to 07-01\n30-minute records")
    _flow_box(ax, 3.55, 4.85, 2.7, 1.0, "fetch_cosmos.py", "ta, rh, tdt1_vwc\nschema + provenance")
    _flow_box(ax, 6.65, 4.85, 2.4, 1.0, "soil_moisture_raw.csv", "2,929 rows\n3 channels")
    _flow_box(ax, 9.45, 4.85, 2.6, 1.0, "preprocess.py",
              "30-min grid\nmedian + moving average\nmin-max scaling")
    _flow_box(ax, 12.45, 4.85, 2.75, 1.0, "processed data",
              "soil_moisture_processed.csv\nmodels/scaler_params.json")
    _arrow(ax, (3.17, 5.35), (3.53, 5.35))
    _arrow(ax, (6.27, 5.35), (6.63, 5.35))
    _arrow(ax, (9.07, 5.35), (9.43, 5.35))
    _arrow(ax, (12.07, 5.35), (12.43, 5.35))

    _flow_box(ax, 12.45, 3.45, 2.75, 0.85, "Chronological split", "80% train / 20% test",
              fc="#e8eaf6", ec="#3949ab")
    _arrow(ax, (13.825, 4.85), (13.825, 4.32))

    # bus from the split down to EDA / Ridge / LSTM
    bus_color = "#5c6bc0"
    ax.plot([13.825, 13.825], [3.45, 3.15], color=bus_color, linewidth=1.6, zorder=3)
    ax.plot([1.75, 13.825], [3.15, 3.15], color=bus_color, linewidth=1.6, zorder=3)
    for x in (1.75, 4.475, 7.425):
        _arrow(ax, (x, 3.15), (x, 2.87), bus_color)

    # ------------------------------------------------------- modelling lane
    _flow_box(ax, 0.6, 1.95, 2.3, 0.9, "EDA", "statistics\nfigures 02-05",
              fc="#e0f7fa", ec="#00838f")
    _flow_box(ax, 3.15, 1.95, 2.65, 0.9, "Ridge regression",
              "lag / rolling features\n24-step (12 h) forecast", fc="#fff3e0", ec="#ef6c00")
    _flow_box(ax, 6.05, 1.95, 2.75, 0.9, "LSTM forecaster",
              "48x3 window, 32 units\nearly stopping", fc="#f3e5f5", ec="#6a1b9a")
    _flow_box(ax, 9.4, 1.95, 2.4, 0.9, "evaluate.py", "RMSE, MAE, MAPE, R2\nvs persistence",
              fc="#eceff1", ec="#37474f")
    _flow_box(ax, 12.45, 1.95, 2.75, 0.9, "outputs/", "metrics, predictions\nfigures 06-12",
              fc="#e0f2f1", ec="#00695c")

    # Ridge output runs above the LSTM box and drops into evaluate.py
    halo = [pe.Stroke(linewidth=4.2, foreground="white"), pe.Normal()]
    ax.plot([5.0, 5.0], [2.85, 3.02], color="#ef6c00", linewidth=1.6, zorder=4, path_effects=halo)
    ax.plot([5.0, 9.4], [3.02, 3.02], color="#ef6c00", linewidth=1.6, zorder=4, path_effects=halo)
    _arrow(ax, (9.4, 3.02), (9.4, 2.87), "#ef6c00")
    _arrow(ax, (8.8, 2.4), (9.38, 2.4), "#6a1b9a")
    _arrow(ax, (11.8, 2.4), (12.43, 2.4))

    _flow_box(ax, 6.05, 0.7, 2.75, 0.8, "TFLite model",
              "models/lstm_humidity.tflite", fc="#f3e5f5", ec="#6a1b9a")
    _flow_box(ax, 9.4, 0.7, 2.4, 0.8, "predict_realtime.py", "last 48 samples\nnext 12 hours",
              fc="#f3e5f5", ec="#6a1b9a")
    _arrow(ax, (7.425, 1.95), (7.425, 1.52), "#6a1b9a")
    _arrow(ax, (8.8, 1.1), (9.38, 1.1), "#6a1b9a")

    ax.text(0.6, 1.0, "Target: humidity_pct\nInputs: temperature_c, humidity_pct, soil_moisture_pct\n"
                      "Horizon: 24 steps x 30 min = 12 hours",
            ha="left", va="center", fontsize=8.2, color="#37474f")

    out = FIGURES / "15_data_flow.png"
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[figure] {out}")
    return out


if __name__ == "__main__":
    wiring_diagram()
    burndown_chart()
    data_flow_diagram()
