"""TrustScoreAI API.

POST /analyze          -> trust score, risk level, reasons and indicators for one image
POST /download-report  -> the same analysis as a PDF report
"""

import os
import shutil
import uuid

from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from services.analysis_pipeline import analyze_image
from services.pdf_generator import generate_pdf
from services.results_formatter import format_results

UPLOAD_DIR = "uploads"

app = FastAPI(title="TrustScoreAI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _analyze_upload(image: UploadFile):
    """Save the upload, analyse it, and always delete the saved copy afterwards."""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    # Keep only the extension from the client's file name, so a crafted name cannot escape the folder.
    extension = os.path.splitext(os.path.basename(image.filename or ""))[1].lower()
    path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}{extension}")
    with open(path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)
    try:
        return format_results(analyze_image(path))
    finally:
        os.remove(path)


@app.post("/analyze")
async def analyze(image: UploadFile = File(...)):
    return _analyze_upload(image)


@app.post("/download-report")
async def download_report(image: UploadFile = File(...)):
    result = _analyze_upload(image)
    pdf = generate_pdf(result, filename=f"report_{uuid.uuid4()}.pdf")
    return FileResponse(
        pdf,
        media_type="application/pdf",
        filename="trustscore_report.pdf",
        background=BackgroundTask(os.remove, pdf),
    )
