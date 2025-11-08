from fastapi import FastAPI, HTTPException, Header, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional
import io, os

from dotenv import load_dotenv

load_dotenv()

from src.ocr.ocr_extractor import extract_text_from_pdf
from src.nlp.clause_detection import detect_clauses
from src.nlp.risk_scorer import score_clauses, highlight_clauses

app = FastAPI(title="Contract Clause Risk Highlighter API", version="1.0.0")

LOCAL_API_KEY = os.getenv("LOCAL_API_KEY", "my-local-key")


@app.post("/analyze")
async def analyze_contract(
        x_api_key: Optional[str] = Header(None),
        file: Optional[UploadFile] = File(None),
        file_name: Optional[str] = Form(None),
        text_extracted: Optional[str] = Form(None),
):
    """Analyze contract clauses from either text or PDF file."""

    # --- Security Check ---
    if x_api_key != LOCAL_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

    # --- Handle Input ---
    text = None
    if file:
        try:
            content = await file.read()
            text = extract_text_from_pdf(io.BytesIO(content))
            file_name = file.filename
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"OCR extraction failed: {e}")
    elif text_extracted:
        text = text_extracted.strip()
    else:
        raise HTTPException(status_code=400, detail="Please provide a PDF file or text content.")

    # --- Run NLP Pipeline ---
    try:
        clauses = detect_clauses(text)
        scored = score_clauses(clauses)
        highlighted = highlight_clauses(scored)

        summary = {
            "high_risk": sum(1 for c in scored if c.get("risk_level") == "High"),
            "medium_risk": sum(1 for c in scored if c.get("risk_level") == "Medium"),
            "low_risk": sum(1 for c in scored if c.get("risk_level") == "Low")
        }

        return {
            "status": "success",
            "file_name": file_name or "text_input",
            "clauses": highlighted,
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing text: {e}")
