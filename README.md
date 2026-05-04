# Resume Radar

Production-style resume analyzer MVP built with Streamlit.

## Features
- PDF resume upload
- Text extraction with robust error handling
- Skill detection
- Missing skills against optional job description
- Resume score (0-100)
- Actionable bullet-point feedback

## Project Structure
- `/Users/amaniziane/Desktop/p3/app.py`
- `/Users/amaniziane/Desktop/p3/utils/pdf_parser.py`
- `/Users/amaniziane/Desktop/p3/utils/analyzer.py`
- `/Users/amaniziane/Desktop/p3/utils/config.py`

## Run
```bash
cd /Users/amaniziane/Desktop/p3
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

## Production Notes
- Uses typed modular code and centralized config/constants.
- Handles invalid/empty/non-readable PDFs gracefully.
- Includes defensive exception handling and logging.
- Heuristic scoring is deterministic for easier testing and observability.
