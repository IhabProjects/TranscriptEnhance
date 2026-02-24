"""
AUI Transcript PDF Parser.

Uses pdfplumber to extract tabular and text data from Al Akhawayn University
unofficial transcripts. The parser is built around the known layout:

  ID : XXXXXX
  Undergraduate Division
  Advisors : ...
  ──────────────────────────────────────────
  Course Number  Title  CR Type  Grade  Rpt  Hrs Att  Hrs Em  Hrs Gpa  Qual Pts  GPA
  2024-2025 Academic Year : Fall Semester
      ARB1241   Arabic Literature   LG  A-   2.00  2.00  2.00  7.34
      ...
      Term Totals :  15.00  15.00  12.00  46.02  3.8400
      Career Totals :  15.00  15.00  12.00  46.02  3.8400
  ...
  Degree Information :
  (1) 'Bachelor of Science'  Date Conferred :
      Major(s)
          Computer Science
"""

import re
import logging
from pathlib import Path
from io import BytesIO
from typing import IO

import pdfplumber

from app.models import (
    Course,
    CumulativeSummary,
    Semester,
    StudentInfo,
    TranscriptData,
)
from app.grades import compute_gpa

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Regex patterns tailored to AUI transcript formatting
# ---------------------------------------------------------------------------

# Matches semester header lines like "2024-2025 Academic Year : Fall Semester"
SEMESTER_HEADER_RE = re.compile(
    r"(\d{4}\s*[-–]\s*\d{4})\s+Academic\s+Year\s*:\s*(.+)",
    re.IGNORECASE,
)

# Matches course rows. The code is always uppercase letters + digits, possibly with "-L", "-HC" suffix.
# Example: "CSC1401  Computer Programming  LG  A-  4.00  4.00  4.00  14.68"
COURSE_CODE_RE = re.compile(
    r"^([A-Z]{2,4}\d{4}(?:[-–][A-Z0-9]+)?)\s+(.+)",
)

# Matches "Term Totals :" or "Career Totals :" summary rows
TOTALS_RE = re.compile(
    r"(Term Totals|Career Totals|Division Career Totals)\s*:", re.IGNORECASE
)

# Student ID line: "ID : 162543" or "ID: 162543"
STUDENT_ID_RE = re.compile(r"ID\s*:\s*(\d+)")

# Honors line — sometimes merged with "Term Totals" on the same PDF line
HONORS_RE = re.compile(r"Honors\s*:\s*(.+)", re.IGNORECASE)

# Pattern to split a merged "Honors : Dean's List  Term Totals : ..." line
HONORS_TOTALS_SPLIT_RE = re.compile(
    r"(Honors\s*:\s*.+?)\s+((?:Term|Career|Division\s+Career)\s+Totals\s*:.*)",
    re.IGNORECASE,
)

# Degree info
DEGREE_RE = re.compile(r"\(\d+\)\s+'([^']+)'\s*Date\s+Conferred", re.IGNORECASE)

# Major line (indented under "Major(s)")
MAJOR_LABEL_RE = re.compile(r"Major\(s\)", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_float(value: str | None) -> float:
    """Convert a string to float, returning 0.0 on failure."""
    if value is None:
        return 0.0
    try:
        return float(value.strip())
    except (ValueError, AttributeError):
        return 0.0


def _clean_text(text: str) -> str:
    """Normalize whitespace and strip junk characters from extracted text."""
    text = text.replace("\xa0", " ")  # non-breaking spaces
    text = re.sub(r"[ \t]+", " ", text)  # collapse multiple spaces
    return text.strip()


def _make_term_label(year_range: str, session: str) -> str:
    """Turn '2024-2025' + 'Fall Semester' into 'Fall 2024'."""
    session_clean = session.strip()
    # Pull the season word (Fall, Spring, Summer, Winter)
    season_match = re.match(r"(Fall|Spring|Summer|Winter)", session_clean, re.IGNORECASE)
    season = season_match.group(1).title() if season_match else session_clean.split()[0]

    years = re.findall(r"\d{4}", year_range)
    if not years:
        return f"{season}"

    # Fall → first year, Spring/Summer → second year
    if season.lower() == "fall":
        return f"{season} {years[0]}"
    else:
        return f"{season} {years[-1]}"


def _extract_numbers_from_end(text: str, count: int = 5) -> list[float]:
    """Pull the last `count` numbers from a text line (used for totals rows).

    AUI totals lines look like:
        Term Totals :  15.00  15.00  12.00  46.02  3.8400
    We grab the trailing floats.
    """
    nums = re.findall(r"[\d]+\.[\d]+", text)
    # Take the last `count` values, pad with 0.0 if fewer
    floats = [float(n) for n in nums]
    while len(floats) < count:
        floats.insert(0, 0.0)
    return floats[-count:]


def _parse_course_line(line: str) -> Course | None:
    """Try to parse a single course row from a text line.

    Expected columns (not always perfectly spaced):
        CODE  TITLE  CR_TYPE  GRADE  [RPT]  HRS_ATT  HRS_EM  HRS_GPA  QUAL_PTS
    """
    match = COURSE_CODE_RE.match(line.strip())
    if not match:
        return None

    code = match.group(1).strip()
    rest = match.group(2).strip()

    # Strategy: find numbers from the right side, then parse the middle for grade info.
    # Numbers at the end: Hrs Att, Hrs Em, Hrs Gpa, Qual Pts (4 numbers)
    number_pattern = re.compile(r"(\d+\.\d+)")
    numbers = number_pattern.findall(rest)

    if len(numbers) < 2:
        # Not enough numeric data — might be a malformed line
        return None

    # The numeric columns are the trailing floats.
    # Typically 4 numbers: Hrs Att, Hrs Em, Hrs Gpa, Qual Pts
    hrs_att = _safe_float(numbers[0]) if len(numbers) >= 1 else 0.0
    hrs_em = _safe_float(numbers[1]) if len(numbers) >= 2 else 0.0
    hrs_gpa = _safe_float(numbers[2]) if len(numbers) >= 3 else 0.0
    qual_pts = _safe_float(numbers[3]) if len(numbers) >= 4 else 0.0

    # Remove numbers from rest to isolate the title + grade portion
    text_part = number_pattern.sub("", rest).strip()
    # Clean up multiple dots/spaces left behind
    text_part = re.sub(r"[.\s]+$", "", text_part).strip()
    text_part = re.sub(r"\s{2,}", "  ", text_part)

    # Now text_part should be like: "Computer Programming  LG  A-"
    # or "First Year Experience Seminar I  PF  P"
    # We split from the right to grab CR_TYPE and GRADE
    tokens = text_part.split()

    # Known credit types and grade values
    cr_types = {"LG", "LC", "PF", "NG", "TR", "AU"}
    all_grades = {
        "A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-",
        "D+", "D", "D-", "F", "P", "NP", "W", "WP", "WF",
        "WIP", "NG", "I", "AU", "TR", "IP",
    }

    grade = ""
    cr_type = "LG"
    title_tokens = list(tokens)  # copy

    # Walk backwards through tokens to find grade and cr_type
    # Grade is usually the last non-number token, cr_type right before it
    if len(tokens) >= 2:
        candidate_grade = tokens[-1].upper()
        candidate_cr = tokens[-2].upper()

        if candidate_grade in all_grades and candidate_cr in cr_types:
            grade = tokens[-1]
            cr_type = tokens[-2]
            title_tokens = tokens[:-2]
        elif candidate_grade in all_grades:
            grade = tokens[-1]
            title_tokens = tokens[:-1]
        elif candidate_cr in all_grades:
            # Sometimes grade might be second-to-last if there's a repeat marker
            grade = tokens[-2]
            title_tokens = tokens[:-2]
    elif len(tokens) == 1:
        if tokens[0].upper() in all_grades:
            grade = tokens[0]
            title_tokens = []

    title = " ".join(title_tokens).strip()
    # Clean stray punctuation from title
    title = re.sub(r"\s+", " ", title).strip()

    if not title and not code:
        return None

    return Course(
        code=code,
        title=title,
        cr_type=cr_type,
        grade=grade,
        credit_hours=hrs_att,
        earned_hours=hrs_em,
        gpa_hours=hrs_gpa,
        quality_points=qual_pts,
    )


# ---------------------------------------------------------------------------
# Main parser
# ---------------------------------------------------------------------------

def parse_transcript(source: str | Path | IO[bytes]) -> TranscriptData:
    """Parse an AUI transcript PDF and return structured data.

    Parameters
    ----------
    source : str | Path | IO[bytes]
        File path to the PDF, or a file-like bytes stream.

    Returns
    -------
    TranscriptData
        Fully parsed transcript with student info, semesters, and cumulative summary.

    Raises
    ------
    FileNotFoundError
        If the path does not exist.
    ValueError
        If the PDF cannot be read or contains no extractable text.
    """
    # Open the PDF
    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {path}")
        pdf = pdfplumber.open(path)
    else:
        pdf = pdfplumber.open(source)

    student_info = StudentInfo()
    semesters: list[Semester] = []
    current_semester: Semester | None = None
    degree_found = False
    looking_for_major = False

    try:
        for page in pdf.pages:
            raw_text = page.extract_text()
            if not raw_text:
                logger.warning("Page %d has no extractable text.", page.page_number)
                continue

            lines = raw_text.split("\n")

            for i, raw_line in enumerate(lines):
                line = _clean_text(raw_line)
                if not line:
                    continue

                # --- Student ID ---
                id_match = STUDENT_ID_RE.search(line)
                if id_match and not student_info.student_id:
                    student_info.student_id = id_match.group(1)
                    continue

                # --- Division ---
                if "undergraduate division" in line.lower() and not student_info.division:
                    student_info.division = "Undergraduate Division"
                    continue

                # --- Semester header ---
                sem_match = SEMESTER_HEADER_RE.search(line)
                if sem_match:
                    # Save previous semester if any
                    if current_semester is not None:
                        semesters.append(current_semester)

                    year_range = sem_match.group(1)
                    session = sem_match.group(2)
                    current_semester = Semester(
                        term=line.strip(),
                        term_label=_make_term_label(year_range, session),
                    )
                    continue

                # --- Honors (may be merged with Term Totals on the same line) ---
                honors_match = HONORS_RE.match(line)
                if honors_match and current_semester is not None:
                    split_match = HONORS_TOTALS_SPLIT_RE.match(line)
                    if split_match:
                        # "Honors : Dean's List  Term Totals : 15.00 ..."
                        honors_part = split_match.group(1)
                        totals_part = split_match.group(2)
                        honors_value = re.sub(r"^Honors\s*:\s*", "", honors_part, flags=re.IGNORECASE).strip()
                        current_semester.honors = honors_value
                        # Process the embedded totals line immediately
                        totals_match_inner = TOTALS_RE.match(totals_part)
                        if totals_match_inner:
                            kind = totals_match_inner.group(1).lower()
                            nums = _extract_numbers_from_end(totals_part, 5)
                            if "term" in kind:
                                current_semester.term_hrs_att = nums[0]
                                current_semester.term_hrs_em = nums[1]
                                current_semester.term_hrs_gpa = nums[2]
                                current_semester.term_qual_pts = nums[3]
                                current_semester.term_gpa = nums[4]
                            elif "career" in kind or "division" in kind:
                                current_semester.career_hrs_att = nums[0]
                                current_semester.career_hrs_em = nums[1]
                                current_semester.career_hrs_gpa = nums[2]
                                current_semester.career_qual_pts = nums[3]
                                current_semester.career_gpa = nums[4]
                    else:
                        current_semester.honors = honors_match.group(1).strip()
                    continue

                # --- Totals rows ---
                totals_match = TOTALS_RE.match(line)
                if totals_match and current_semester is not None:
                    kind = totals_match.group(1).lower()
                    nums = _extract_numbers_from_end(line, 5)
                    # nums = [hrs_att, hrs_em, hrs_gpa, qual_pts, gpa]

                    if "term" in kind:
                        current_semester.term_hrs_att = nums[0]
                        current_semester.term_hrs_em = nums[1]
                        current_semester.term_hrs_gpa = nums[2]
                        current_semester.term_qual_pts = nums[3]
                        current_semester.term_gpa = nums[4]
                    elif "career" in kind or "division" in kind:
                        current_semester.career_hrs_att = nums[0]
                        current_semester.career_hrs_em = nums[1]
                        current_semester.career_hrs_gpa = nums[2]
                        current_semester.career_qual_pts = nums[3]
                        current_semester.career_gpa = nums[4]
                    continue

                # --- Degree information ---
                degree_match = DEGREE_RE.search(line)
                if degree_match:
                    student_info.degree = degree_match.group(1).strip()
                    degree_found = True
                    continue

                if "degree information" in line.lower():
                    degree_found = True
                    continue

                # --- Major ---
                if MAJOR_LABEL_RE.search(line):
                    looking_for_major = True
                    continue

                if looking_for_major:
                    # The next non-empty line after "Major(s)" is the major name
                    candidate = line.strip()
                    if candidate and not candidate.startswith("Page"):
                        student_info.major = candidate
                    looking_for_major = False
                    continue

                # --- Course row ---
                if current_semester is not None and not degree_found:
                    course = _parse_course_line(line)
                    if course is not None:
                        current_semester.courses.append(course)

            # end of line loop
        # end of page loop

        # Don't forget the last semester
        if current_semester is not None:
            semesters.append(current_semester)

    finally:
        pdf.close()

    # Build cumulative summary from the last semester's career totals
    cumulative = CumulativeSummary()
    if semesters:
        last = semesters[-1]
        cumulative.total_hrs_att = last.career_hrs_att
        cumulative.total_hrs_em = last.career_hrs_em
        cumulative.total_gpa_hours = last.career_hrs_gpa
        cumulative.total_quality_points = last.career_qual_pts
        cumulative.cumulative_gpa = last.career_gpa

    return TranscriptData(
        student_info=student_info,
        semesters=semesters,
        cumulative=cumulative,
    )


def parse_transcript_bytes(data: bytes) -> TranscriptData:
    """Convenience wrapper: parse a transcript from raw bytes (e.g. file upload)."""
    return parse_transcript(BytesIO(data))
