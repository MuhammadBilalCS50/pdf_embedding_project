# PDF Embedding CSV Generator

This project reads text from a PDF file, splits it into chunks, creates OpenAI embeddings using the LangChain framework, and saves the text chunks with their embeddings into a CSV file.

## Features

- FastAPI backend
- React + Vite frontend
- PDF text extraction with LangChain `PyPDFLoader`
- Text chunking with `RecursiveCharacterTextSplitter`
- OpenAI embeddings with `langchain-openai`
- CSV output containing:
  - `chunk_id`
  - `source_file`
  - `page`
  - `text`
  - `embedding`

## Project Structure

```text
pdf_embedding_project/
├── backend/
│   ├── __init__.py
│   ├── embedding_service.py
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── main.jsx
│       └── style.css
├── data/
├── outputs/
├── .env.example
├── embed_pdf_to_csv.py
├── requirements.txt
└── README.md
```

## 1. Configure OpenAI API Key

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then add your key:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

## 2. Backend Setup

At project root:

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Backend will run at:

```text
http://127.0.0.1:8000
```

## 3. Frontend Setup

At project root/frontend:

```bash
npm install
npm run dev
```

Frontend will run at:

```text
http://localhost:5173
```

## 4. Using the Web App

1. Start the backend.
2. Start the frontend.
3. Open the frontend URL in your browser.
4. Upload a PDF.
5. Click **Create embeddings CSV**.
6. Download the generated CSV.

## 5. Optional CLI Usage

You can also generate embeddings directly from the command line:

```bash
python embed_pdf_to_csv.py path/to/file.pdf --output outputs/my_embeddings.csv
```

Optional chunk settings:

```bash
python embed_pdf_to_csv.py path/to/file.pdf --chunk-size 1000 --chunk-overlap 150
```

## Notes

- Scanned image-only PDFs may not produce text unless OCR is added.
- Embeddings are saved as Python-style lists in the CSV `embedding` column.
- Very large PDFs may take longer and may use more OpenAI API credits.
