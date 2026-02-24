"""
FastAPI application for AUI Transcript extraction and report generation.

Endpoints:
    POST /extract              – Upload a PDF, get structured JSON back.
    POST /extract/file         – Provide a local file path, get structured JSON.
    POST /generate-report      – Upload a PDF, get a professional PDF report back.
    POST /generate-report/file – Provide a local file path, get a PDF report back.
    GET  /health               – Simple health check.
"""

import logging
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

from app.models import TranscriptData
from app.parser import parse_transcript, parse_transcript_bytes
from app.report import generate_report

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AUI Transcript Extractor",
    description=(
        "Extracts structured academic data from Al Akhawayn University (AUI) "
        "transcripts in PDF format. Upload a PDF and receive clean JSON with "
        "student info, semester breakdowns, course details, and GPA calculations. "
        "Can also generate professional PDF reports with charts and analytics."
    ),
    version="1.2.0",
)

_default_origins = "http://localhost:3000,http://127.0.0.1:3000"
_origins = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", _default_origins).split(",")
    if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
async def health_check():
    """Simple health probe."""
    return {"status": "ok"}


@app.post("/extract", response_model=TranscriptData)
async def extract_from_upload(file: UploadFile = File(...)):
    """Upload an AUI transcript PDF and get structured JSON output.

    The uploaded file must be a valid PDF. Returns parsed student info,
    semesters with course data, and cumulative GPA summary.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are accepted. Please upload a .pdf file.",
        )

    try:
        contents = await file.read()
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        result = parse_transcript_bytes(contents)
        logger.info(
            "Parsed transcript: student_id=%s, semesters=%d",
            result.student_info.student_id,
            len(result.semesters),
        )
        return result

    except ValueError as exc:
        logger.error("Parse error: %s", exc)
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {exc}")
    except Exception as exc:
        logger.exception("Unexpected error during extraction")
        raise HTTPException(status_code=500, detail=f"Internal error: {exc}")


@app.post("/extract/file", response_model=TranscriptData)
async def extract_from_path(
    file_path: str = Query(..., description="Absolute or relative path to the PDF file"),
):
    """Parse a transcript PDF from a local file path.

    Useful for batch processing or when the PDF is already on the server.
    """
    path = Path(file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
    if not path.suffix.lower() == ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    try:
        result = parse_transcript(path)
        logger.info(
            "Parsed transcript from file: student_id=%s, semesters=%d",
            result.student_info.student_id,
            len(result.semesters),
        )
        return result

    except ValueError as exc:
        logger.error("Parse error: %s", exc)
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {exc}")
    except Exception as exc:
        logger.exception("Unexpected error during extraction")
        raise HTTPException(status_code=500, detail=f"Internal error: {exc}")


# ---------------------------------------------------------------------------
# Report generation endpoints
# ---------------------------------------------------------------------------

@app.post("/generate-report")
async def generate_report_from_upload(file: UploadFile = File(...)):
    """Upload an AUI transcript PDF and receive a professional PDF report.

    The returned PDF includes GPA trend charts, grade distribution pie chart,
    semester-by-semester course tables, and academic insights — suitable for
    internship applications or graduate school submissions.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are accepted. Please upload a .pdf file.",
        )

    try:
        contents = await file.read()
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        data = parse_transcript_bytes(contents)
        logger.info(
            "Generating report: student_id=%s, semesters=%d",
            data.student_info.student_id,
            len(data.semesters),
        )
        pdf_bytes = generate_report(data)

        student_id = data.student_info.student_id or "unknown"
        filename = f"transcript_report_{student_id}.pdf"

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    except ValueError as exc:
        logger.error("Parse error: %s", exc)
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {exc}")
    except Exception as exc:
        logger.exception("Unexpected error during report generation")
        raise HTTPException(status_code=500, detail=f"Internal error: {exc}")


@app.post("/generate-report/file")
async def generate_report_from_path(
    file_path: str = Query(..., description="Absolute or relative path to the PDF file"),
):
    """Generate a professional PDF report from a local transcript file path."""
    path = Path(file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
    if not path.suffix.lower() == ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    try:
        data = parse_transcript(path)
        logger.info(
            "Generating report from file: student_id=%s, semesters=%d",
            data.student_info.student_id,
            len(data.semesters),
        )
        pdf_bytes = generate_report(data)

        student_id = data.student_info.student_id or "unknown"
        filename = f"transcript_report_{student_id}.pdf"

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    except ValueError as exc:
        logger.error("Parse error: %s", exc)
        raise HTTPException(status_code=422, detail=f"Failed to parse PDF: {exc}")
    except Exception as exc:
        logger.exception("Unexpected error during report generation")
        raise HTTPException(status_code=500, detail=f"Internal error: {exc}")


# ---------------------------------------------------------------------------
# Order submission endpoint (used by the frontend upload form)
# ---------------------------------------------------------------------------

@app.post("/submit-order")
async def submit_order(
    transcript: UploadFile = File(...),
    payment_screenshot: UploadFile = File(...),
    email: str = Form(...),
):
    """Accept a transcript + payment screenshot + email from the frontend.

    Generates the report immediately and returns it as a downloadable PDF.
    In production you'd verify payment and queue email delivery; for now
    we generate on the spot so the user gets instant feedback.
    """
    if not transcript.filename or not transcript.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Transcript must be a PDF file.")

    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="A valid email is required.")

    try:
        pdf_contents = await transcript.read()
        if len(pdf_contents) == 0:
            raise HTTPException(status_code=400, detail="Transcript file is empty.")

        # Read the payment screenshot (we log it but don't process it yet)
        payment_data = await payment_screenshot.read()
        logger.info(
            "Order received: email=%s, transcript=%s (%d bytes), payment=%s (%d bytes)",
            email,
            transcript.filename,
            len(pdf_contents),
            payment_screenshot.filename,
            len(payment_data),
        )

        # Parse transcript and generate report
        data = parse_transcript_bytes(pdf_contents)
        pdf_bytes = generate_report(data)

        order_id = uuid.uuid4().hex[:12]
        student_id = data.student_info.student_id or "unknown"
        filename = f"transcript_report_{student_id}.pdf"

        logger.info("Order %s fulfilled for %s", order_id, email)

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "X-Order-Id": order_id,
            },
        )

    except ValueError as exc:
        logger.error("Parse error in order: %s", exc)
        raise HTTPException(status_code=422, detail=f"Failed to parse transcript: {exc}")
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unexpected error during order processing")
        raise HTTPException(status_code=500, detail=f"Internal error: {exc}")


# ---------------------------------------------------------------------------
# Standalone usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) < 2:
        print("Usage: python -m app.main <path_to_transcript.pdf>")
        sys.exit(1)

    pdf_path = sys.argv[1]
    data = parse_transcript(pdf_path)
    print(json.dumps(data.model_dump(), indent=2))
