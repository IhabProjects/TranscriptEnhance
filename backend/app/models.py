"""
Pydantic models for AUI transcript data.
Mirrors the JSON output structure requested by the user.
"""

from pydantic import BaseModel, Field
from typing import Optional


class Course(BaseModel):
    """Single course entry within a semester."""
    code: str = Field(..., description="Course code like CSC1401")
    title: str = Field(..., description="Course name")
    cr_type: str = Field("LG", description="Credit type: LG, LC, PF, NG")
    grade: str = Field(..., description="Letter grade: A+, A, A-, B+, WIP, NG, P, etc.")
    repeat: Optional[str] = Field(None, description="Repeat indicator if present")
    credit_hours: float = Field(..., description="Attempted credit hours (Hrs Att)")
    earned_hours: float = Field(0.0, description="Earned credit hours (Hrs Em)")
    gpa_hours: float = Field(0.0, description="GPA hours (Hrs Gpa)")
    quality_points: float = Field(0.0, description="Quality points (Qual Pts)")


class Semester(BaseModel):
    """One academic term/semester block."""
    term: str = Field(..., description="e.g. '2024-2025 Academic Year : Fall Semester'")
    term_label: str = Field("", description="Short label like 'Fall 2024'")
    courses: list[Course] = Field(default_factory=list)
    honors: Optional[str] = Field(None, description="e.g. Dean's List")

    # Term totals (from the 'Term Totals' row)
    term_hrs_att: float = Field(0.0)
    term_hrs_em: float = Field(0.0)
    term_hrs_gpa: float = Field(0.0)
    term_qual_pts: float = Field(0.0)
    term_gpa: float = Field(0.0)

    # Career totals (running cumulative, from the 'Career Totals' row)
    career_hrs_att: float = Field(0.0)
    career_hrs_em: float = Field(0.0)
    career_hrs_gpa: float = Field(0.0)
    career_qual_pts: float = Field(0.0)
    career_gpa: float = Field(0.0)


class StudentInfo(BaseModel):
    """Top-level student metadata pulled from the transcript header."""
    student_id: Optional[str] = Field(None, description="ID number from the transcript")
    name: Optional[str] = Field(None, description="Student full name (if present)")
    cin: Optional[str] = Field(None, description="CIN if listed separately")
    major: Optional[str] = Field(None, description="Declared major")
    degree: Optional[str] = Field(None, description="e.g. Bachelor of Science")
    division: Optional[str] = Field(None, description="e.g. Undergraduate Division")
    birth_date: Optional[str] = Field(None, description="Date of birth if present")


class CumulativeSummary(BaseModel):
    """Final cumulative numbers from the last Career Totals row."""
    total_hrs_att: float = Field(0.0, description="Total attempted hours")
    total_hrs_em: float = Field(0.0, description="Total earned hours")
    total_gpa_hours: float = Field(0.0, description="Total GPA hours")
    total_quality_points: float = Field(0.0, description="Total quality points")
    cumulative_gpa: float = Field(0.0, description="Overall cumulative GPA")


class TranscriptData(BaseModel):
    """Full parsed transcript output."""
    student_info: StudentInfo
    semesters: list[Semester] = Field(default_factory=list)
    cumulative: CumulativeSummary
