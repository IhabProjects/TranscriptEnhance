"""
AUI grade-point mapping and GPA calculation helpers.

Grade scale follows the standard US 4.0 scale used at Al Akhawayn University.
Non-GPA grades (P, WIP, NG, W, I, etc.) are excluded from GPA computation.
"""

# Standard letter-grade to quality-point mapping (4.0 scale)
GRADE_POINTS: dict[str, float] = {
    "A+": 4.00,
    "A":  4.00,
    "A-": 3.67,
    "B+": 3.33,
    "B":  3.00,
    "B-": 2.67,
    "C+": 2.33,
    "C":  2.00,
    "C-": 1.67,
    "D+": 1.33,
    "D":  1.00,
    "D-": 0.67,
    "F":  0.00,
}

# Grades that do NOT count toward GPA calculation
NON_GPA_GRADES: set[str] = {
    "P", "NP",      # Pass / No Pass
    "W", "WP", "WF",  # Withdrawal variants
    "WIP",           # Work In Progress
    "NG",            # No Grade
    "I",             # Incomplete
    "AU",            # Audit
    "TR",            # Transfer (sometimes)
    "IP",            # In Progress
}


def is_gpa_grade(grade: str) -> bool:
    """Return True if the grade counts toward GPA."""
    return grade.upper().strip() in GRADE_POINTS


def grade_to_points(grade: str) -> float | None:
    """Convert a letter grade to its quality-point value, or None if non-GPA."""
    return GRADE_POINTS.get(grade.upper().strip())


def compute_gpa(gpa_hours: float, quality_points: float) -> float:
    """Compute GPA from total GPA hours and quality points.

    Returns 0.0 if gpa_hours is zero (avoids division by zero).
    """
    if gpa_hours <= 0:
        return 0.0
    return round(quality_points / gpa_hours, 4)


def compute_quality_points(grade: str, credit_hours: float) -> float:
    """Calculate quality points for a single course.

    quality_points = grade_point_value * credit_hours
    Returns 0.0 for non-GPA grades.
    """
    pts = grade_to_points(grade)
    if pts is None:
        return 0.0
    return round(pts * credit_hours, 2)
