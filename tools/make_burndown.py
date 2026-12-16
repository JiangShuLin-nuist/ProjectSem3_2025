"""Build the Part-1 Agile workbook: sprint plan, user stories, burndown chart.

    python tools/make_burndown.py

Creates ``outputs/Sprint_Burndown.xlsx`` with four sheets:
    Sprint Plan  - one two-week sprint, tasks, estimates, status
    User Stories - story / acceptance criteria / priority / estimate
    Burndown     - ideal vs actual remaining hours + embedded line chart
    Daily Scrum  - stand-up notes
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parent.parent / "outputs" / "Sprint_Burndown.xlsx"
SPRINT_START = date(2025, 9, 15)
SPRINT_DAYS = 14

TASKS = [
    # id, user story, acceptance criteria, priority, estimate_h, day_done, status
    ("US01", "As a student, I want to research the sensors so that I buy compatible hardware.",
     "DHT22 + capacitive probe + MCP3008 chosen and documented", "High", 2, 1, "Done"),
    ("US02", "As a student, I want to wire the sensors to the Pi so that readings are stable.",
     "10 consecutive readings without a CRC error", "High", 4, 4, "Done"),
    ("US03", "As a student, I want a logger that samples every 30 minutes so that I get 2+ days of data.",
     "CSV grows by one row per 30 min over 48 h", "High", 3, 6, "Done"),
    ("US04", "As a student, I want to clean and denoise the data so that spikes do not fool the model.",
     "No NaN / duplicate timestamps after preprocessing", "High", 4, 8, "Done"),
    ("US05", "As a student, I want descriptive statistics and trend plots so that I understand the data.",
     "Stats table + time-series + correlation figures", "Medium", 3, 9, "Done"),
    ("US06", "As a student, I want a linear-regression baseline so that I have a reference forecast.",
     "12-hour forecast with RMSE and R2 reported", "Medium", 3, 10, "Done"),
    ("US07", "As a student, I want a lightweight LSTM so that non-linear patterns are captured.",
     "LSTM trains on the Pi/laptop and beats naive baseline", "High", 5, 12, "Done"),
    ("US08", "As a student, I want to evaluate both models so that I can pick the better one.",
     "Comparison table + error-vs-horizon chart", "High", 3, 12, "Done"),
    ("US09", "As a student, I want a real-time prediction script so that the Pi can warn about drying.",
     "latest 48 samples -> next 24 steps printed", "Medium", 3, 13, "Done"),
    ("US10", "As a student, I want the code on GitHub with meaningful commits so that work is traceable.",
     "Repository ProjectSem3_2025 with >= 15 commits", "Medium", 2, 13, "Done"),
    ("US11", "As a student, I want a report and a video so that the project can be assessed.",
     "PDF report + <10 min video URL", "High", 8, 14, "Done"),
]

STANDUP = [
    ("D1", "Kick-off", "Sprint goal agreed, repository created", "US01", ""),
    ("D2", "Research", "Sensors ordered, pinout drafted", "US01", "Delivery delay risk"),
    ("D3", "Wiring", "DHT22 on GPIO4, probe on MCP3008 CH0", "US02", ""),
    ("D4", "Wiring", "First stable readings, pull-up resistor fixed noise", "US02", ""),
    ("D5", "Logging", "Cron entry installed, logger appends CSV", "US03", ""),
    ("D6", "Logging", "48 h of data collected, gap handling added", "US03", ""),
    ("D7", "Preprocess", "Median + moving average implemented and plotted", "US04", ""),
    ("D8", "Preprocess", "Min-max scaling and scaler JSON done", "US04", ""),
    ("D9", "EDA", "Statistics and four figures produced", "US05", ""),
    ("D10", "Regression", "Ridge model, 24-step output, metrics saved", "US06", ""),
    ("D11", "LSTM", "Windowed dataset built, first training run", "US07", "Overfitting on 7-day set"),
    ("D12", "LSTM", "Dropout + early stopping, LSTM beats baseline", "US07", ""),
    ("D13", "Evaluate", "Comparison charts and real-time script", "US08", ""),
    ("D14", "Submit", "Report PDF, video uploaded, repository tagged v1.0", "US11", ""),
]

# remaining hours measured at the end of each sprint day (includes partial work)
ACTUAL_REMAINING = [40, 38, 34, 30, 27, 24, 20, 16, 13, 10, 6, 3, 2, 0]

THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(bold=True, color="FFFFFF")


def style_header(ws, row: int, columns: int) -> None:
    for col in range(1, columns + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center")


def autosize(ws) -> None:
    for column in ws.columns:
        width = max(len(str(cell.value)) if cell.value is not None else 0 for cell in column)
        ws.column_dimensions[get_column_letter(column[0].column)].width = min(60, max(10, width + 2))


def build() -> Path:
    workbook = Workbook()

    # ------------------------------------------------------------------ plan
    plan = workbook.active
    plan.title = "Sprint Plan"
    plan.append(["Raspberry Pi Plant Moisture Sensor Prediction - Sprint 1"])
    plan.append([f"Sprint: {SPRINT_START:%d %b %Y} -> "
                 f"{SPRINT_START + timedelta(days=SPRINT_DAYS - 1):%d %b %Y}  "
                 f"({SPRINT_DAYS} days, single 2-week sprint)"])
    plan.append(["Sprint goal: working Pi logger + 12-hour humidity forecast + report/video"])
    plan.append([])
    plan.append(["ID", "User story", "Acceptance criteria", "Priority",
                 "Estimate (h)", "Day completed", "Status"])
    style_header(plan, 5, 7)
    for task in TASKS:
        plan.append(list(task))
    total_row = plan.max_row + 1
    plan.cell(row=total_row, column=1, value="TOTAL")
    plan.cell(row=total_row, column=5, value=f"=SUM(E6:E{total_row - 1})")
    for col in range(1, 8):
        plan.cell(row=total_row, column=col).font = Font(bold=True)
    for row in plan.iter_rows(min_row=6, max_row=plan.max_row, max_col=7):
        for cell in row:
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    autosize(plan)

    # --------------------------------------------------------------- stories
    stories = workbook.create_sheet("User Stories")
    stories.append(["ID", "Story", "Acceptance criteria", "Priority", "Estimate (h)", "Status"])
    style_header(stories, 1, 6)
    for task in TASKS:
        stories.append([task[0], task[1], task[2], task[3], task[4], task[6]])
    for row in stories.iter_rows(min_row=2, max_row=stories.max_row, max_col=6):
        for cell in row:
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    autosize(stories)

    # -------------------------------------------------------------- burndown
    burn = workbook.create_sheet("Burndown")
    burn.append(["Day", "Date", "Estimated remaining (h)", "Actual remaining (h)"])
    style_header(burn, 1, 4)
    total_hours = sum(task[4] for task in TASKS)
    for day in range(SPRINT_DAYS):
        burn.append([
            day + 1,
            (SPRINT_START + timedelta(days=day)).strftime("%Y-%m-%d"),
            round(total_hours * (1 - day / (SPRINT_DAYS - 1)), 2),
            ACTUAL_REMAINING[day],
        ])
    for row in burn.iter_rows(min_row=2, max_row=burn.max_row, max_col=4):
        for cell in row:
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="center")

    chart = LineChart()
    chart.title = "Sprint 1 Burndown - estimated (ideal) vs actual hours"
    chart.style = 12
    chart.y_axis.title = "Remaining work (hours)"
    chart.x_axis.title = "Sprint day"
    chart.height, chart.width = 9, 18
    data = Reference(burn, min_col=3, max_col=4, min_row=1, max_row=burn.max_row)
    categories = Reference(burn, min_col=1, min_row=2, max_row=burn.max_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(categories)
    for series in chart.series:
        series.smooth = False
        series.marker.symbol = "circle"
        series.marker.size = 6
    burn.add_chart(chart, "F2")
    autosize(burn)

    # ------------------------------------------------------------ daily scrum
    scrum = workbook.create_sheet("Daily Scrum")
    scrum.append(["Day", "Focus", "What was completed", "Story", "Blocker / note"])
    style_header(scrum, 1, 5)
    for entry in STANDUP:
        scrum.append(list(entry))
    for row in scrum.iter_rows(min_row=2, max_row=scrum.max_row, max_col=5):
        for cell in row:
            cell.border = BORDER
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    autosize(scrum)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(f"[burndown] workbook written -> {path}")
