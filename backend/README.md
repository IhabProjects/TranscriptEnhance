# AUI Transcript Extractor & Report Generator

A FastAPI service that extracts structured academic data from **Al Akhawayn University (AUI)** transcripts in PDF format and generates professional PDF reports with charts and analytics.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
uvicorn app.main:app --reload --port 8000

# Or parse a PDF directly from the command line
python -m app.main path/to/transcript.pdf
```

## API Endpoints

| Method | Endpoint               | Description                                   |
|--------|------------------------|-----------------------------------------------|
| GET    | `/health`              | Health check                                  |
| POST   | `/extract`             | Upload a PDF file, get JSON back              |
| POST   | `/extract/file`        | Pass a local file path, get JSON back         |
| POST   | `/generate-report`     | Upload a PDF, get a professional PDF report   |
| POST   | `/generate-report/file`| Pass a local file path, get a PDF report back |
| GET    | `/docs`                | Interactive Swagger UI                        |

### Example: Extract data as JSON

```bash
curl -X POST http://localhost:8000/extract \
  -F "file=@transcript.pdf"
```

### Example: Generate PDF report

```bash
# From file upload
curl -X POST http://localhost:8000/generate-report \
  -F "file=@transcript.pdf" -o report.pdf

# From local file path
curl -X POST "http://localhost:8000/generate-report/file?file_path=pdf_files/transcript.pdf" \
  -o report.pdf
```

## Generated Report Sections

1. **Header** — Student identity, cumulative GPA hero number, credit hours
2. **GPA Analysis** — Line chart (semester vs cumulative GPA), semester breakdown table with best/worst highlighted
3. **Grade Distribution** — Pie chart + stats table
4. **Course Performance** — Semester-grouped tables with color-coded grades and honor roll badges
5. **Academic Insights** — Top courses, Dean's List appearances, heaviest course loads, perfect semesters

## Project Structure

```
app/
├── __init__.py   # Package marker
├── main.py       # FastAPI app & endpoints
├── models.py     # Pydantic data models
├── parser.py     # PDF extraction logic (pdfplumber)
├── grades.py     # Grade-point mapping & GPA helpers
└── report.py     # PDF report generator (reportlab + matplotlib)
```

## Output Format

```json
{
  "student_info": {
    "student_id": "162543",
    "major": "Computer Science",
    "degree": "Bachelor of Science",
    "division": "Undergraduate Division"
  },
  "semesters": [
    {
      "term_label": "Fall 2024",
      "courses": [
        {
          "code": "CSC1401",
          "title": "Computer Programming",
          "grade": "A-",
          "credit_hours": 4.0,
          "quality_points": 14.68
        }
      ],
      "term_gpa": 3.84,
      "honors": "Dean's List"
    }
  ],
  "cumulative": {
    "total_hrs_att": 37.0,
    "total_quality_points": 125.01,
    "cumulative_gpa": 3.79
  }
}
```
