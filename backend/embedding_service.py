from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import List

import pandas as pd
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


def _get_embeddings_client() -> OpenAIEmbeddings:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to a .env file or environment variable.")

    model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    return OpenAIEmbeddings(model=model, api_key=api_key)


def read_pdf_and_split(pdf_path: str | Path, chunk_size: int = 1000, chunk_overlap: int = 150):
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)


def create_embeddings_csv(
    pdf_path: str | Path,
    output_csv: str | Path | None = None,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> Path:
    chunks = read_pdf_and_split(pdf_path, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    if not chunks:
        raise RuntimeError("No text chunks were extracted from the PDF.")

    texts: List[str] = [doc.page_content.replace("\x00", "").strip() for doc in chunks]
    metadatas = [doc.metadata for doc in chunks]

    embeddings_client = _get_embeddings_client()
    vectors = embeddings_client.embed_documents(texts)

    rows = []
    for idx, (text, vector, metadata) in enumerate(zip(texts, vectors, metadatas), start=1):
        rows.append(
            {
                "chunk_id": idx,
                "source_file": Path(pdf_path).name,
                "page": metadata.get("page", ""),
                "text": text,
                "embedding": vector,
            }
        )

    if output_csv is None:
        output_csv = OUTPUT_DIR / f"embeddings_{Path(pdf_path).stem}_{uuid.uuid4().hex[:8]}.csv"
    else:
        output_csv = Path(output_csv)
        output_csv.parent.mkdir(parents=True, exist_ok=True)

    pd.DataFrame(rows).to_csv(output_csv, index=False)
    return Path(output_csv)
