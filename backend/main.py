from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.embedding_service import DATA_DIR, OUTPUT_DIR, create_embeddings_csv

app = FastAPI(title="PDF Embedding CSV Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {"status": "ok", "message": "PDF Embedding CSV Generator API is running."}


@app.post("/api/embed-pdf")
def embed_pdf(
    file: UploadFile = File(...),
    chunk_size: int = Form(1000),
    chunk_overlap: int = Form(150),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    safe_name = Path(file.filename).name
    pdf_path = DATA_DIR / f"{uuid.uuid4().hex}_{safe_name}"

    try:
        with pdf_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        csv_path = create_embeddings_csv(
            pdf_path=pdf_path,
            output_csv=OUTPUT_DIR / f"{pdf_path.stem}_embeddings.csv",
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        return {
            "message": "Embeddings created successfully.",
            "csv_file": csv_path.name,
            "download_url": f"/api/download/{csv_path.name}",
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    finally:
        file.file.close()


@app.get("/api/download/{filename}")
def download_csv(filename: str):
    csv_path = OUTPUT_DIR / Path(filename).name
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="CSV file not found.")
    return FileResponse(
        path=csv_path,
        media_type="text/csv",
        filename=csv_path.name,
    )
