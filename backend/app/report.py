"""
Professional PDF report generator for AUI transcript data.

Builds a multi-section, multi-page report using ReportLab for layout and
Matplotlib for charts.  Designed to be polished enough for grad-school
applications, internship packets, or academic advising meetings.

Sections:
    1. Header        — student identity, GPA gauge, key stat cards
    2. GPA Analysis  — trend line chart, semester table with delta arrows
    3. Credit Hours  — grouped bar chart (attempted / earned / GPA hours)
    4. Grade Dist.   — donut chart + stats table side-by-side
    5. Subject Areas — horizontal bar chart by department prefix
    6. Degree Progress — progress bar, hours remaining, GPA projections
    7. Course Tables — per-semester tables with color-coded grades
    8. Insights      — computed academic highlights & observations
"""

from __future__ import annotations

import io
import logging
import math
import re
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.doctemplate import NextPageTemplate

from app.models import TranscriptData, Semester, Course
from app.grades import is_gpa_grade, GRADE_POINTS

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------

NAVY        = colors.HexColor("#1B2A4A")
DARK_BLUE   = colors.HexColor("#2C3E6B")
MID_BLUE    = colors.HexColor("#3A5BA0")
LIGHT_BLUE  = colors.HexColor("#D6E4F0")
ACCENT_GOLD = colors.HexColor("#C9A84C")
BG_GRAY     = colors.HexColor("#F4F5F7")
TEXT_DARK    = colors.HexColor("#1E1E1E")
TEXT_MED     = colors.HexColor("#4A4A4A")
TEXT_LIGHT   = colors.HexColor("#7A7A7A")
WHITE        = colors.white
SUCCESS_BG   = colors.HexColor("#E8F5E9")
WARNING_BG   = colors.HexColor("#FFF3E0")

GRADE_COLORS: dict[str, colors.Color] = {
    "A+": colors.HexColor("#1B5E20"), "A": colors.HexColor("#2E7D32"),
    "A-": colors.HexColor("#388E3C"),
    "B+": colors.HexColor("#0277BD"), "B": colors.HexColor("#0288D1"),
    "B-": colors.HexColor("#039BE5"),
    "C+": colors.HexColor("#F57F17"), "C": colors.HexColor("#F9A825"),
    "C-": colors.HexColor("#FBC02D"),
    "D+": colors.HexColor("#E65100"), "D": colors.HexColor("#EF6C00"),
    "D-": colors.HexColor("#F57C00"),
    "F":  colors.HexColor("#B71C1C"),
}

# Matplotlib palettes
PIE_PALETTE = [
    "#1B5E20", "#2E7D32", "#43A047",
    "#0277BD", "#0288D1", "#039BE5",
    "#F57F17", "#F9A825", "#FBC02D",
    "#E65100", "#EF6C00", "#F57C00",
    "#B71C1C",
    "#78909C", "#B0BEC5",
]

SUBJECT_PALETTE = [
    "#3A5BA0", "#C9A84C", "#2E7D32", "#E65100", "#7B1FA2",
    "#00838F", "#AD1457", "#4E342E", "#37474F", "#1565C0",
    "#00695C", "#BF360C", "#283593", "#558B2F",
]

PAGE_W, PAGE_H = letter
MARGIN = 0.6 * inch
CONTENT_W = PAGE_W - 2 * MARGIN

# Typical AUI Bachelor's degree requirement
DEGREE_TOTAL_CREDITS = 126


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------

def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "RTitle", parent=base["Title"],
            fontName="Helvetica-Bold", fontSize=22,
            textColor=WHITE, alignment=TA_CENTER, leading=28,
        ),
        "subtitle": ParagraphStyle(
            "RSub", parent=base["Normal"],
            fontName="Helvetica", fontSize=11,
            textColor=colors.HexColor("#D6E4F0"), alignment=TA_CENTER, leading=16,
        ),
        "section": ParagraphStyle(
            "RSec", parent=base["Heading2"],
            fontName="Helvetica-Bold", fontSize=14,
            textColor=NAVY, spaceAfter=6, spaceBefore=14, leading=18,
        ),
        "subsection": ParagraphStyle(
            "RSubSec", parent=base["Heading3"],
            fontName="Helvetica-Bold", fontSize=11,
            textColor=DARK_BLUE, spaceAfter=4, spaceBefore=8, leading=14,
        ),
        "body": ParagraphStyle(
            "RBody", parent=base["Normal"],
            fontName="Helvetica", fontSize=9,
            textColor=TEXT_DARK, leading=13,
        ),
        "body_bold": ParagraphStyle(
            "RBold", parent=base["Normal"],
            fontName="Helvetica-Bold", fontSize=9,
            textColor=TEXT_DARK, leading=13,
        ),
        "body_center": ParagraphStyle(
            "RBodyC", parent=base["Normal"],
            fontName="Helvetica", fontSize=9,
            textColor=TEXT_DARK, leading=13, alignment=TA_CENTER,
        ),
        "small": ParagraphStyle(
            "RSmall", parent=base["Normal"],
            fontName="Helvetica", fontSize=7.5,
            textColor=TEXT_MED, leading=10,
        ),
        "small_center": ParagraphStyle(
            "RSmallC", parent=base["Normal"],
            fontName="Helvetica", fontSize=7.5,
            textColor=TEXT_MED, leading=10, alignment=TA_CENTER,
        ),
        "stat_value": ParagraphStyle(
            "RStatV", parent=base["Normal"],
            fontName="Helvetica-Bold", fontSize=24,
            textColor=WHITE, alignment=TA_CENTER, leading=30,
        ),
        "stat_value_big": ParagraphStyle(
            "RStatVB", parent=base["Normal"],
            fontName="Helvetica-Bold", fontSize=36,
            textColor=ACCENT_GOLD, alignment=TA_CENTER, leading=42,
        ),
        "stat_label": ParagraphStyle(
            "RStatL", parent=base["Normal"],
            fontName="Helvetica", fontSize=8,
            textColor=colors.HexColor("#D6E4F0"), alignment=TA_CENTER, leading=11,
        ),
        "insight_title": ParagraphStyle(
            "RInsT", parent=base["Normal"],
            fontName="Helvetica-Bold", fontSize=10,
            textColor=NAVY, leading=14,
        ),
        "insight_body": ParagraphStyle(
            "RInsB", parent=base["Normal"],
            fontName="Helvetica", fontSize=9,
            textColor=TEXT_MED, leading=13,
        ),
        "progress_label": ParagraphStyle(
            "RProg", parent=base["Normal"],
            fontName="Helvetica-Bold", fontSize=10,
            textColor=NAVY, leading=14, alignment=TA_CENTER,
        ),
        "projection_body": ParagraphStyle(
            "RProjB", parent=base["Normal"],
            fontName="Helvetica", fontSize=8.5,
            textColor=TEXT_MED, leading=12,
        ),
    }


# ---------------------------------------------------------------------------
# Chart helpers
# ---------------------------------------------------------------------------

def _fig_to_image(fig: plt.Figure, max_width: float, max_height: float) -> Image:
    """Render a Matplotlib figure to a ReportLab Image, preserving aspect ratio.

    The image is scaled to fit within *max_width* x *max_height* without
    any stretching or squishing.
    """
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight",
                facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    buf.seek(0)

    # Read actual pixel dimensions to compute the true aspect ratio
    from PIL import Image as PILImage
    pil_img = PILImage.open(buf)
    px_w, px_h = pil_img.size
    buf.seek(0)

    aspect = px_w / px_h if px_h else 1.0

    # Scale to fit inside the bounding box while keeping the ratio
    w = max_width
    h = w / aspect
    if h > max_height:
        h = max_height
        w = h * aspect

    return Image(buf, width=w, height=h)


def _build_gpa_chart(semesters: list[Semester]) -> Image | None:
    """Line chart: semester GPA vs cumulative GPA with shaded area.
    Height scales with the number of semesters.
    """
    graded = [s for s in semesters if s.term_gpa > 0 or s.term_hrs_gpa > 0]
    if len(graded) < 1:
        return None

    labels = [s.term_label for s in graded]
    term_gpas = [s.term_gpa for s in graded]
    cum_gpas = [s.career_gpa for s in graded]
    n = len(labels)

    # Scale figure width to data; keep height compact
    fig_w = max(4.0, min(6.5, 1.5 * n + 1.0))
    fig_h = max(1.8, min(2.4, 0.45 * n + 1.0))

    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor("#FAFBFD")
    ax.set_facecolor("#FAFBFD")

    x = np.arange(n)
    ax.fill_between(x, cum_gpas, alpha=0.08, color="#C9A84C")

    ax.plot(x, term_gpas, marker="o", markersize=7, linewidth=2.2,
            color="#3A5BA0", label="Semester GPA", zorder=3)
    ax.plot(x, cum_gpas, marker="D", markersize=5, linewidth=2.2,
            color="#C9A84C", linestyle="--", label="Cumulative GPA", zorder=3)

    ax.axhline(y=4.0, color="#1B5E20", linewidth=0.8, linestyle=":", alpha=0.5)
    ax.axhline(y=3.5, color="#E65100", linewidth=0.7, linestyle=":", alpha=0.4)
    ax.text(n - 0.5, 3.52, "Dean's List cutoff", fontsize=6,
            color="#E65100", alpha=0.7, ha="right")

    for i, (tg, cg) in enumerate(zip(term_gpas, cum_gpas)):
        offset_y = 10 if tg >= cg else -14
        ax.annotate(f"{tg:.2f}", (i, tg), textcoords="offset points",
                     xytext=(0, offset_y), ha="center", fontsize=7,
                     fontweight="bold", color="#3A5BA0")
        offset_y2 = -13 if cg <= tg else 10
        ax.annotate(f"{cg:.2f}", (i, cg), textcoords="offset points",
                     xytext=(0, offset_y2), ha="center", fontsize=6.5,
                     color="#9E8230")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylabel("GPA", fontsize=8, color="#4A4A4A")
    ax.set_ylim(0, 4.5)
    ax.yaxis.set_major_locator(ticker.MultipleLocator(0.5))
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.legend(loc="lower right", fontsize=7, framealpha=0.9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout(pad=0.3)

    img_h = max(1.6, min(2.1, 0.4 * n + 0.8))
    return _fig_to_image(fig, CONTENT_W, img_h * inch)


def _build_credits_chart(semesters: list[Semester]) -> Image | None:
    """Grouped bar chart: attempted / earned / GPA hours per semester.
    Height scales with semester count.
    """
    active = [s for s in semesters if s.term_hrs_att > 0]
    if not active:
        return None

    labels = [s.term_label for s in active]
    attempted = [s.term_hrs_att for s in active]
    earned = [s.term_hrs_em for s in active]
    gpa_hrs = [s.term_hrs_gpa for s in active]
    n = len(labels)

    fig_w = max(4.0, min(6.5, 1.5 * n + 1.0))
    fig_h = max(1.6, min(2.2, 0.4 * n + 0.8))

    x = np.arange(n)
    bar_w = min(0.25, 0.7 / 3)

    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    fig.patch.set_facecolor("#FAFBFD")
    ax.set_facecolor("#FAFBFD")

    bars1 = ax.bar(x - bar_w, attempted, bar_w, label="Attempted",
                   color="#3A5BA0", edgecolor="white", linewidth=0.5)
    bars2 = ax.bar(x, earned, bar_w, label="Earned",
                   color="#C9A84C", edgecolor="white", linewidth=0.5)
    bars3 = ax.bar(x + bar_w, gpa_hrs, bar_w, label="GPA Hours",
                   color="#2E7D32", edgecolor="white", linewidth=0.5)

    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.annotate(f"{height:.0f}", xy=(bar.get_x() + bar.get_width() / 2, height),
                            xytext=(0, 2), textcoords="offset points",
                            ha="center", fontsize=6, color="#4A4A4A")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylabel("Credit Hours", fontsize=8, color="#4A4A4A")
    ax.legend(fontsize=7, loc="upper right", framealpha=0.9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    fig.tight_layout(pad=0.3)

    img_h = max(1.4, min(1.9, 0.35 * n + 0.7))
    return _fig_to_image(fig, CONTENT_W, img_h * inch)


def _build_grade_donut(semesters: list[Semester]) -> Image | None:
    """Donut chart showing grade distribution with center text."""
    grade_counts: Counter[str] = Counter()
    for sem in semesters:
        for c in sem.courses:
            g = c.grade.upper().strip()
            if g:
                grade_counts[g] += 1

    if not grade_counts:
        return None

    def sort_key(item):
        g = item[0]
        if g in GRADE_POINTS:
            return (0, -GRADE_POINTS[g])
        return (1, 0)

    sorted_grades = sorted(grade_counts.items(), key=sort_key)
    labels = [g for g, _ in sorted_grades]
    sizes = [cnt for _, cnt in sorted_grades]
    pie_colors = PIE_PALETTE[:len(labels)]
    total = sum(sizes)

    fig, ax = plt.subplots(figsize=(2.8, 2.8))
    fig.patch.set_facecolor("#FAFBFD")

    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct=lambda p: f"{p:.0f}%" if p > 4 else "",
        colors=pie_colors, startangle=140,
        pctdistance=0.78, labeldistance=1.12,
        wedgeprops={"linewidth": 1.5, "edgecolor": "white", "width": 0.45},
    )
    for t in texts:
        t.set_fontsize(7)
        t.set_fontweight("bold")
    for at in autotexts:
        at.set_fontsize(6)
        at.set_color("white")
        at.set_fontweight("bold")

    # Center text
    ax.text(0, 0.08, str(total), fontsize=18, fontweight="bold",
            ha="center", va="center", color="#1B2A4A")
    ax.text(0, -0.18, "courses", fontsize=7, ha="center", va="center", color="#7A7A7A")

    ax.set_title("Grade Distribution", fontsize=9, fontweight="bold",
                  color="#1B2A4A", pad=6)
    fig.tight_layout(pad=0.2)
    return _fig_to_image(fig, 2.5 * inch, 2.5 * inch)


def _build_subject_chart(semesters: list[Semester]) -> Image | None:
    """Horizontal bar chart: credit hours by subject area (course prefix)."""
    dept_hours: defaultdict[str, float] = defaultdict(float)
    dept_courses: defaultdict[str, int] = defaultdict(int)

    for sem in semesters:
        for c in sem.courses:
            prefix = re.match(r"([A-Z]{2,4})", c.code)
            if prefix:
                dept = prefix.group(1)
                dept_hours[dept] += c.credit_hours
                dept_courses[dept] += 1

    if not dept_hours:
        return None

    # Sort by total hours descending
    sorted_depts = sorted(dept_hours.items(), key=lambda x: x[1], reverse=True)
    depts = [d for d, _ in sorted_depts]
    hours = [h for _, h in sorted_depts]
    counts = [dept_courses[d] for d in depts]
    bar_colors = SUBJECT_PALETTE[:len(depts)]

    n_depts = len(depts)
    fig_h = max(1.2, min(3.5, 0.3 * n_depts + 0.4))
    fig, ax = plt.subplots(figsize=(5.5, fig_h))
    fig.patch.set_facecolor("#FAFBFD")
    ax.set_facecolor("#FAFBFD")

    y = np.arange(n_depts)
    bar_height = min(0.6, 0.8 / max(1, n_depts / 6))
    bars = ax.barh(y, hours, height=bar_height, color=bar_colors,
                   edgecolor="white", linewidth=0.5)

    ax.set_yticks(y)
    ax.set_yticklabels([f"{d}  ({counts[i]} course{'s' if counts[i] > 1 else ''})"
                        for i, d in enumerate(depts)], fontsize=7)

    for bar, h in zip(bars, hours):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{h:.0f} hrs", va="center", fontsize=6.5, color="#4A4A4A",
                fontweight="bold")

    ax.set_xlabel("Credit Hours", fontsize=8, color="#4A4A4A")
    ax.set_title("Credit Hours by Subject Area", fontsize=9,
                  fontweight="bold", color="#1B2A4A", pad=6)
    ax.invert_yaxis()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    fig.tight_layout(pad=0.3)

    img_h = max(1.0, min(3.0, 0.25 * n_depts + 0.4))
    return _fig_to_image(fig, CONTENT_W, img_h * inch)


    # GPA gauge removed — replaced by a clean text stat card in the header


# ---------------------------------------------------------------------------
# Table builders
# ---------------------------------------------------------------------------

def _semester_summary_table(semesters: list[Semester], styles: dict) -> Table:
    """Semester breakdown table with GPA delta/trend column."""
    header = [
        Paragraph("<b>Semester</b>", styles["small"]),
        Paragraph("<b>Courses</b>", styles["small_center"]),
        Paragraph("<b>Credit Hrs</b>", styles["small_center"]),
        Paragraph("<b>GPA Hrs</b>", styles["small_center"]),
        Paragraph("<b>Qual Pts</b>", styles["small_center"]),
        Paragraph("<b>Term GPA</b>", styles["small_center"]),
        Paragraph("<b>Cum. GPA</b>", styles["small_center"]),
        Paragraph("<b>Trend</b>", styles["small_center"]),
        Paragraph("<b>Honors</b>", styles["small"]),
    ]
    rows = [header]

    best_gpa, worst_gpa = 0.0, 5.0
    best_idx, worst_idx = 0, 0
    prev_cum_gpa = 0.0

    for i, s in enumerate(semesters):
        if s.term_hrs_gpa > 0:
            if s.term_gpa >= best_gpa:
                best_gpa, best_idx = s.term_gpa, i
            if s.term_gpa <= worst_gpa:
                worst_gpa, worst_idx = s.term_gpa, i

        # Trend arrow and delta
        trend_text = ""
        if s.term_hrs_gpa > 0 and prev_cum_gpa > 0:
            delta = s.career_gpa - prev_cum_gpa
            if delta > 0.005:
                trend_text = f'<font color="#2E7D32"><b>&#9650; +{delta:.2f}</b></font>'
            elif delta < -0.005:
                trend_text = f'<font color="#E65100"><b>&#9660; {delta:.2f}</b></font>'
            else:
                trend_text = '<font color="#7A7A7A"><b>&#9654; 0.00</b></font>'
        elif s.term_hrs_gpa > 0:
            trend_text = '<font color="#3A5BA0"><b>&#9733; Start</b></font>'

        if s.term_hrs_gpa > 0:
            prev_cum_gpa = s.career_gpa

        honor_text = ""
        if s.honors:
            honor_text = f'<font color="#C9A84C"><b>&#9733; {s.honors}</b></font>'

        rows.append([
            Paragraph(s.term_label, styles["small"]),
            Paragraph(str(len(s.courses)), styles["small_center"]),
            Paragraph(f"{s.term_hrs_att:.0f}", styles["small_center"]),
            Paragraph(f"{s.term_hrs_gpa:.0f}", styles["small_center"]),
            Paragraph(f"{s.term_qual_pts:.2f}", styles["small_center"]),
            Paragraph(f"<b>{s.term_gpa:.2f}</b>", styles["small_center"]),
            Paragraph(f"{s.career_gpa:.2f}", styles["small_center"]),
            Paragraph(trend_text, styles["small_center"]),
            Paragraph(honor_text, styles["small"]),
        ])

    col_w = [0.9*inch, 0.52*inch, 0.6*inch, 0.52*inch, 0.6*inch,
             0.58*inch, 0.58*inch, 0.65*inch, 0.95*inch]
    tbl = Table(rows, colWidths=col_w, repeatRows=1)

    style_cmds: list = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ALIGN", (1, 1), (-2, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D0D5DD")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, BG_GRAY]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]

    if best_gpa > 0:
        style_cmds.append(("BACKGROUND", (0, best_idx + 1), (-1, best_idx + 1), SUCCESS_BG))
    if worst_gpa < 5.0 and worst_idx != best_idx:
        style_cmds.append(("BACKGROUND", (0, worst_idx + 1), (-1, worst_idx + 1), WARNING_BG))

    tbl.setStyle(TableStyle(style_cmds))
    return tbl


def _grade_stats_table(semesters: list[Semester], styles: dict) -> Table:
    """Compact grade frequency table alongside the donut chart."""
    counts: Counter[str] = Counter()
    for s in semesters:
        for c in s.courses:
            g = c.grade.upper().strip()
            if g:
                counts[g] += 1

    def sort_key(item):
        g = item[0]
        return (0, -GRADE_POINTS[g]) if g in GRADE_POINTS else (1, 0)

    sorted_items = sorted(counts.items(), key=sort_key)
    total = sum(counts.values())

    # Compute A-rate and avg GPA for the summary row
    a_count = sum(c for g, c in counts.items() if g.startswith("A"))
    gpa_grades = [(g, c) for g, c in counts.items() if g in GRADE_POINTS]
    weighted_sum = sum(GRADE_POINTS[g] * c for g, c in gpa_grades)
    total_gpa_count = sum(c for _, c in gpa_grades)

    header = [
        Paragraph("<b>Grade</b>", styles["small"]),
        Paragraph("<b>Count</b>", styles["small_center"]),
        Paragraph("<b>%</b>", styles["small_center"]),
    ]
    rows = [header]
    for grade, cnt in sorted_items:
        pct = (cnt / total * 100) if total else 0
        rows.append([
            Paragraph(f"<b>{grade}</b>", styles["small"]),
            Paragraph(str(cnt), styles["small_center"]),
            Paragraph(f"{pct:.0f}%", styles["small_center"]),
        ])

    # Summary row
    a_pct = (a_count / total * 100) if total else 0
    avg_gpa = (weighted_sum / total_gpa_count) if total_gpa_count else 0
    rows.append([
        Paragraph("<b>Summary</b>", styles["small"]),
        Paragraph(f"A-rate: {a_pct:.0f}%", styles["small"]),
        Paragraph(f"Avg: {avg_gpa:.2f}", styles["small"]),
    ])

    tbl = Table(rows, colWidths=[0.7*inch, 0.62*inch, 0.55*inch], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("BACKGROUND", (0, -1), (-1, -1), LIGHT_BLUE),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D0D5DD")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [WHITE, BG_GRAY]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return tbl


def _course_table_for_semester(sem: Semester, styles: dict) -> Table:
    header = [
        Paragraph("<b>Code</b>", styles["small"]),
        Paragraph("<b>Course Title</b>", styles["small"]),
        Paragraph("<b>Type</b>", styles["small_center"]),
        Paragraph("<b>Grade</b>", styles["small_center"]),
        Paragraph("<b>Credits</b>", styles["small_center"]),
        Paragraph("<b>Earned</b>", styles["small_center"]),
        Paragraph("<b>GPA Hrs</b>", styles["small_center"]),
        Paragraph("<b>Qual Pts</b>", styles["small_center"]),
    ]
    rows = [header]

    for c in sem.courses:
        grade_upper = c.grade.upper()
        grade_color = GRADE_COLORS.get(grade_upper, TEXT_MED)
        hex_color = grade_color.hexval() if hasattr(grade_color, "hexval") else "#4A4A4A"

        rows.append([
            Paragraph(f"<b>{c.code}</b>", styles["small"]),
            Paragraph(c.title, styles["small"]),
            Paragraph(c.cr_type, styles["small_center"]),
            Paragraph(f'<font color="{hex_color}"><b>{c.grade}</b></font>',
                      styles["small_center"]),
            Paragraph(f"{c.credit_hours:.0f}", styles["small_center"]),
            Paragraph(f"{c.earned_hours:.0f}", styles["small_center"]),
            Paragraph(f"{c.gpa_hours:.0f}", styles["small_center"]),
            Paragraph(f"{c.quality_points:.2f}", styles["small_center"]),
        ])

    # Totals footer row
    rows.append([
        Paragraph("", styles["small"]),
        Paragraph("<b>Semester Totals</b>", styles["small"]),
        Paragraph("", styles["small"]),
        Paragraph("", styles["small"]),
        Paragraph(f"<b>{sem.term_hrs_att:.0f}</b>", styles["small_center"]),
        Paragraph(f"<b>{sem.term_hrs_em:.0f}</b>", styles["small_center"]),
        Paragraph(f"<b>{sem.term_hrs_gpa:.0f}</b>", styles["small_center"]),
        Paragraph(f"<b>{sem.term_qual_pts:.2f}</b>", styles["small_center"]),
    ])

    col_w = [0.85*inch, 2.05*inch, 0.42*inch, 0.5*inch,
             0.52*inch, 0.5*inch, 0.52*inch, 0.6*inch]
    tbl = Table(rows, colWidths=col_w, repeatRows=1)

    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("BACKGROUND", (0, -1), (-1, -1), LIGHT_BLUE),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D0D5DD")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [WHITE, BG_GRAY]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return tbl


# ---------------------------------------------------------------------------
# Degree progress + GPA projections
# ---------------------------------------------------------------------------

def _build_degree_progress_section(data: TranscriptData, styles: dict) -> list:
    """Build a degree progress section with a visual bar and GPA projections."""
    elements: list = []
    cum = data.cumulative
    earned = cum.total_hrs_em
    remaining = max(0, DEGREE_TOTAL_CREDITS - earned)
    pct = min(earned / DEGREE_TOTAL_CREDITS * 100, 100)

    # Progress bar via a table hack — one filled cell, one empty
    fill_w = max(0.1 * inch, (CONTENT_W - 0.8 * inch) * (pct / 100))
    empty_w = max(0, (CONTENT_W - 0.8 * inch) - fill_w)

    progress_row = [[
        Paragraph(f"<b>{pct:.0f}%</b>", ParagraphStyle(
            "ProgFill", fontName="Helvetica-Bold", fontSize=8,
            textColor=WHITE, alignment=TA_CENTER, leading=12)),
        Paragraph("", styles["small"]),
    ]]
    progress_bar = Table(progress_row, colWidths=[fill_w, empty_w])
    progress_bar.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), MID_BLUE),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#E0E3E8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))

    elements.append(Paragraph(
        f"<b>{earned:.0f}</b> of <b>{DEGREE_TOTAL_CREDITS}</b> credit hours earned"
        f"  •  <b>{remaining:.0f}</b> remaining",
        styles["body_center"],
    ))
    elements.append(Spacer(1, 4))
    elements.append(progress_bar)
    elements.append(Spacer(1, 8))

    # Semesters to graduate estimate
    # Average earned hours per completed semester (non-WIP semesters)
    completed_sems = [s for s in data.semesters if s.term_hrs_em > 0]
    if completed_sems and remaining > 0:
        avg_per_sem = sum(s.term_hrs_em for s in completed_sems) / len(completed_sems)
        est_sems = math.ceil(remaining / avg_per_sem) if avg_per_sem > 0 else 0
        elements.append(Paragraph(
            f"At your current pace ({avg_per_sem:.0f} hrs/semester), "
            f"you need approximately <b>{est_sems} more semester{'s' if est_sems != 1 else ''}</b> "
            f"to complete your degree.",
            styles["projection_body"],
        ))
        elements.append(Spacer(1, 6))

    # GPA projections for WIP courses
    wip_courses = [c for s in data.semesters for c in s.courses
                   if c.grade.upper() == "WIP" and c.credit_hours > 0]
    wip_gpa_courses = [c for c in wip_courses if c.cr_type == "LG"]
    wip_total_hrs = sum(c.credit_hours for c in wip_gpa_courses)

    if wip_gpa_courses and cum.total_gpa_hours > 0:
        elements.append(Paragraph(
            f"<b>GPA Projections</b> — if your {len(wip_gpa_courses)} "
            f"in-progress courses ({wip_total_hrs:.0f} GPA hrs) result in:",
            styles["body_bold"],
        ))
        elements.append(Spacer(1, 3))

        scenarios = [
            ("All A's (4.00)", 4.00),
            ("All B+'s (3.33)", 3.33),
            ("All B's (3.00)", 3.00),
            ("Mix A/B (3.50)", 3.50),
        ]

        proj_header = [Paragraph("<b>Scenario</b>", styles["small"]),
                       Paragraph("<b>Projected GPA</b>", styles["small_center"]),
                       Paragraph("<b>Change</b>", styles["small_center"])]
        proj_rows = [proj_header]

        for label, assumed_gpa in scenarios:
            new_qp = cum.total_quality_points + (assumed_gpa * wip_total_hrs)
            new_hrs = cum.total_gpa_hours + wip_total_hrs
            new_gpa = new_qp / new_hrs if new_hrs > 0 else 0
            delta = new_gpa - cum.cumulative_gpa
            delta_color = "#2E7D32" if delta >= 0 else "#E65100"
            delta_sign = "+" if delta >= 0 else ""
            proj_rows.append([
                Paragraph(label, styles["small"]),
                Paragraph(f"<b>{new_gpa:.4f}</b>", styles["small_center"]),
                Paragraph(
                    f'<font color="{delta_color}"><b>{delta_sign}{delta:.4f}</b></font>',
                    styles["small_center"]),
            ])

        proj_tbl = Table(proj_rows, colWidths=[2.0*inch, 1.2*inch, 1.0*inch], repeatRows=1)
        proj_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), DARK_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D0D5DD")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, BG_GRAY]),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(proj_tbl)

    return elements


# ---------------------------------------------------------------------------
# Insight computation
# ---------------------------------------------------------------------------

def _compute_insights(data: TranscriptData) -> list[tuple[str, str]]:
    insights: list[tuple[str, str]] = []
    cum = data.cumulative

    graded_courses: list[tuple[str, Course]] = []
    for sem in data.semesters:
        for c in sem.courses:
            if is_gpa_grade(c.grade):
                graded_courses.append((sem.term_label, c))

    if graded_courses:
        # Best grade courses
        best_pts = max(GRADE_POINTS.get(c.grade.upper(), 0) for _, c in graded_courses)
        best_grade = [g for g, p in GRADE_POINTS.items() if p == best_pts][0]
        best_list = [f"{c.title} ({lbl})" for lbl, c in graded_courses
                     if GRADE_POINTS.get(c.grade.upper(), 0) == best_pts]
        if len(best_list) > 3:
            best_str = ", ".join(best_list[:3]) + f" and {len(best_list) - 3} more"
        else:
            best_str = ", ".join(best_list)
        insights.append(("Top Performing Courses",
                         f"Achieved {best_grade} in: {best_str}"))

        # Lowest grade courses
        worst_pts = min(GRADE_POINTS.get(c.grade.upper(), 4) for _, c in graded_courses)
        worst_list = [f"{c.title} — {c.grade} ({lbl})" for lbl, c in graded_courses
                      if GRADE_POINTS.get(c.grade.upper(), 4) == worst_pts]
        insights.append(("Areas for Improvement", ", ".join(worst_list[:3])))

        # Average quality points per course
        total_qp = sum(c.quality_points for _, c in graded_courses)
        avg_qp = total_qp / len(graded_courses)
        insights.append(("Avg Quality Points / Course", f"{avg_qp:.2f}"))

    # GPA standing
    if cum.cumulative_gpa >= 3.5:
        standing = "Magna Cum Laude range (3.50+)"
    elif cum.cumulative_gpa >= 3.0:
        standing = "Cum Laude range (3.00+)"
    elif cum.cumulative_gpa >= 2.0:
        standing = "Good Standing (2.00+)"
    else:
        standing = "Below Good Standing"
    insights.append(("Academic Standing", f"{cum.cumulative_gpa:.2f} GPA — {standing}"))

    # Heaviest semester
    loaded = [(s.term_label, s.term_hrs_att) for s in data.semesters if s.term_hrs_att > 0]
    if loaded:
        heaviest = max(loaded, key=lambda t: t[1])
        lightest = min(loaded, key=lambda t: t[1])
        insights.append(("Heaviest Semester",
                         f"{heaviest[0]} — {heaviest[1]:.0f} credit hours"))
        if lightest != heaviest:
            insights.append(("Lightest Semester",
                             f"{lightest[0]} — {lightest[1]:.0f} credit hours"))

    # Perfect semesters
    perfect = [s.term_label for s in data.semesters
               if s.term_gpa >= 4.0 and s.term_hrs_gpa > 0]
    if perfect:
        insights.append(("Perfect 4.0 Semesters",
                         f"{len(perfect)}x — {', '.join(perfect)}"))

    # Dean's List
    honors_sems = [s.term_label for s in data.semesters if s.honors]
    if honors_sems:
        total_graded_sems = sum(1 for s in data.semesters if s.term_hrs_gpa > 0)
        rate = (len(honors_sems) / total_graded_sems * 100) if total_graded_sems else 0
        insights.append(("Dean's List",
                         f"{len(honors_sems)} of {total_graded_sems} semesters "
                         f"({rate:.0f}%) — {', '.join(honors_sems)}"))

    # Credit efficiency: earned vs attempted
    if cum.total_hrs_att > 0:
        efficiency = cum.total_hrs_em / cum.total_hrs_att * 100
        insights.append(("Credit Efficiency",
                         f"{efficiency:.0f}% of attempted hours earned "
                         f"({cum.total_hrs_em:.0f}/{cum.total_hrs_att:.0f})"))

    # Total unique subjects
    prefixes = set()
    for s in data.semesters:
        for c in s.courses:
            m = re.match(r"([A-Z]{2,4})", c.code)
            if m:
                prefixes.add(m.group(1))
    if prefixes:
        insights.append(("Subject Breadth",
                         f"{len(prefixes)} departments — {', '.join(sorted(prefixes))}"))

    # Courses completed vs in-progress
    completed = sum(1 for s in data.semesters for c in s.courses
                    if c.grade.upper() not in ("WIP", "IP"))
    in_progress = sum(1 for s in data.semesters for c in s.courses
                      if c.grade.upper() in ("WIP", "IP"))
    total = completed + in_progress
    insights.append(("Course Count",
                     f"{completed} completed, {in_progress} in progress, {total} total"))

    return insights


# ---------------------------------------------------------------------------
# Page backgrounds
# ---------------------------------------------------------------------------

HEADER_BAND_H = 2.0 * inch  # title + subtitle + stat cards row

def _draw_page_1(canvas, doc):
    """Page 1: navy header band + gold stripe + footer."""
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_H - HEADER_BAND_H, PAGE_W, HEADER_BAND_H, fill=1, stroke=0)
    canvas.setFillColor(ACCENT_GOLD)
    canvas.rect(0, PAGE_H - HEADER_BAND_H - 3, PAGE_W, 3, fill=1, stroke=0)
    _draw_footer(canvas, doc)
    canvas.restoreState()


def _draw_later_pages(canvas, doc):
    """Pages 2+: thin navy top bar + footer."""
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_H - 0.3 * inch, PAGE_W, 0.3 * inch, fill=1, stroke=0)
    canvas.setFillColor(ACCENT_GOLD)
    canvas.rect(0, PAGE_H - 0.3 * inch - 2, PAGE_W, 2, fill=1, stroke=0)
    _draw_footer(canvas, doc)
    canvas.restoreState()


def _draw_footer(canvas, doc):
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(colors.HexColor("#7A7A7A"))
    canvas.drawCentredString(PAGE_W / 2, 0.32 * inch,
                              f"AUI Transcript Report  |  Page {doc.page}")
    canvas.drawRightString(PAGE_W - MARGIN, 0.32 * inch,
                            "Generated by TranscriptEnhance")
    canvas.drawString(MARGIN, 0.32 * inch, "Al Akhawayn University")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_report(data: TranscriptData) -> bytes:
    """Build a comprehensive PDF report from parsed transcript data."""
    buf = io.BytesIO()
    styles = _build_styles()

    # ---- Frame calculations ----
    # Page 1: navy header band = 1.75 inch from top, content starts inside it
    # but must not bleed below the footer (0.5 inch from bottom)
    header_band_h = 1.75 * inch
    footer_reserve = 0.5 * inch

    frame_p1 = Frame(
        MARGIN, footer_reserve,
        CONTENT_W, PAGE_H - MARGIN - footer_reserve,
        id="page1",
    )
    # Later pages: thin 0.3-inch top bar, content starts below it
    topbar_h = 0.3 * inch + 4  # bar + gold stripe + breathing room
    frame_pn = Frame(
        MARGIN, footer_reserve,
        CONTENT_W, PAGE_H - footer_reserve - topbar_h - 0.1 * inch,
        id="later",
    )

    tmpl_p1 = PageTemplate(id="first", frames=[frame_p1], onPage=_draw_page_1)
    tmpl_pn = PageTemplate(id="later", frames=[frame_pn], onPage=_draw_later_pages)

    doc = BaseDocTemplate(buf, pagesize=letter,
                          leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=MARGIN)
    doc.addPageTemplates([tmpl_p1, tmpl_pn])

    story: list = []
    info = data.student_info
    cum = data.cumulative

    # ==================================================================
    # HEADER (inside the navy band on page 1)
    # ==================================================================
    story.append(Spacer(1, 4))
    story.append(Paragraph("Academic Transcript Report", styles["title"]))
    story.append(Spacer(1, 2))

    name_str = info.name or f"Student {info.student_id or 'N/A'}"
    subtitle_parts = [name_str]
    if info.student_id:
        subtitle_parts.append(f"ID: {info.student_id}")
    if info.major:
        subtitle_parts.append(info.major)
    if info.degree:
        subtitle_parts.append(info.degree)
    story.append(Paragraph("  |  ".join(subtitle_parts), styles["subtitle"]))
    story.append(Spacer(1, 8))

    # Stat cards row — 5 uniform text cards, GPA gets the hero treatment
    completed_count = sum(1 for s in data.semesters for c in s.courses
                         if c.grade.upper() not in ("WIP", "IP"))
    honors_count = sum(1 for s in data.semesters if s.honors)

    stat_cards = [
        [Paragraph(f"{cum.cumulative_gpa:.2f}", styles["stat_value_big"]),
         Paragraph("Cumulative GPA", styles["stat_label"])],
        [Paragraph(f"{cum.total_hrs_em:.0f}", styles["stat_value"]),
         Paragraph("Hours Earned", styles["stat_label"])],
        [Paragraph(str(len(data.semesters)), styles["stat_value"]),
         Paragraph("Semesters", styles["stat_label"])],
        [Paragraph(str(completed_count), styles["stat_value"]),
         Paragraph("Courses Done", styles["stat_label"])],
        [Paragraph(str(honors_count), styles["stat_value"]),
         Paragraph("Dean's List", styles["stat_label"])],
    ]

    card_w = CONTENT_W / 5
    stat_table = Table([stat_cards], colWidths=[card_w] * 5)
    stat_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(stat_table)
    story.append(Spacer(1, 14))

    # ** Switch template NOW so any overflow from page 1 uses the later template **
    story.append(NextPageTemplate("later"))

    # ==================================================================
    # GPA ANALYSIS — chart + table kept together when possible
    # ==================================================================
    gpa_section: list = [Paragraph("GPA Analysis", styles["section"])]
    gpa_chart = _build_gpa_chart(data.semesters)
    if gpa_chart:
        gpa_section.append(gpa_chart)
        gpa_section.append(Spacer(1, 6))
    gpa_section.append(_semester_summary_table(data.semesters, styles))
    gpa_section.append(Spacer(1, 6))
    story.append(KeepTogether(gpa_section))

    # ==================================================================
    # CREDIT HOURS ANALYSIS
    # ==================================================================
    credits_chart = _build_credits_chart(data.semesters)
    if credits_chart:
        credit_section = [
            Paragraph("Credit Hours Analysis", styles["section"]),
            credits_chart,
            Spacer(1, 6),
        ]
        story.append(KeepTogether(credit_section))

    # ==================================================================
    # GRADE DISTRIBUTION (donut + stats side-by-side)
    # ==================================================================
    grade_section: list = [Paragraph("Grade Distribution", styles["section"])]

    donut_img = _build_grade_donut(data.semesters)
    stats_tbl = _grade_stats_table(data.semesters, styles)

    if donut_img:
        side_by_side = Table(
            [[donut_img, stats_tbl]],
            colWidths=[2.7 * inch, 2.1 * inch],
        )
        side_by_side.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ]))
        grade_section.append(side_by_side)
    else:
        grade_section.append(stats_tbl)
    grade_section.append(Spacer(1, 6))
    story.append(KeepTogether(grade_section))

    # ==================================================================
    # SUBJECT AREA BREAKDOWN
    # ==================================================================
    subject_chart = _build_subject_chart(data.semesters)
    if subject_chart:
        subject_section = [
            Paragraph("Subject Area Breakdown", styles["section"]),
            subject_chart,
            Spacer(1, 6),
        ]
        story.append(KeepTogether(subject_section))

    # ==================================================================
    # DEGREE PROGRESS + GPA PROJECTIONS
    # ==================================================================
    # Suggest a new page if less than 3 inches remain, but don't force one
    story.append(CondPageBreak(3.0 * inch))

    degree_section = [Paragraph("Degree Progress", styles["section"])]
    degree_section.extend(_build_degree_progress_section(data, styles))
    degree_section.append(Spacer(1, 8))
    story.append(KeepTogether(degree_section))

    # ==================================================================
    # COURSE PERFORMANCE (per-semester tables)
    # ==================================================================
    story.append(Paragraph("Course Performance", styles["section"]))
    story.append(Spacer(1, 4))

    for sem in data.semesters:
        label_parts = [f"<b>{sem.term_label}</b>"]
        if sem.term_gpa > 0:
            label_parts.append(f"GPA: {sem.term_gpa:.2f}")
        if sem.term_hrs_att > 0:
            label_parts.append(f"Credits: {sem.term_hrs_att:.0f}")
        if sem.honors:
            label_parts.append(f'<font color="#C9A84C">&#9733; {sem.honors}</font>')

        sem_header_text = "  |  ".join(label_parts)
        block = [
            Paragraph(sem_header_text, styles["body_bold"]),
            Spacer(1, 3),
            _course_table_for_semester(sem, styles),
            Spacer(1, 10),
        ]
        story.append(KeepTogether(block))

    # ==================================================================
    # ACADEMIC INSIGHTS
    # ==================================================================
    story.append(CondPageBreak(2.5 * inch))
    story.append(Paragraph("Academic Insights", styles["section"]))
    story.append(Spacer(1, 4))

    insights = _compute_insights(data)
    insight_rows = []
    for title, body in insights:
        insight_rows.append([
            Paragraph(f"<b>{title}</b>", styles["insight_title"]),
            Paragraph(body, styles["insight_body"]),
        ])

    if insight_rows:
        insight_tbl = Table(
            insight_rows,
            colWidths=[1.8 * inch, CONTENT_W - 1.8 * inch],
        )
        insight_tbl.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E0E3E8")),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, BG_GRAY]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(insight_tbl)

    doc.build(story)
    return buf.getvalue()
