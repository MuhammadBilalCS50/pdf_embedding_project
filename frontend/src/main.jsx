import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

const API_BASE = 'http://127.0.0.1:8000';

function App() {
  const [file, setFile] = useState(null);
  const [chunkSize, setChunkSize] = useState(1000);
  const [chunkOverlap, setChunkOverlap] = useState(150);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setResult(null);

    if (!file) {
      setError('Please select a PDF file first.');
      return;
    }

    const formData = new FormData();
    formData.append('file', file);
    formData.append('chunk_size', String(chunkSize));
    formData.append('chunk_overlap', String(chunkOverlap));

    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/embed-pdf`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to create embeddings.');
      }
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <section className="card">
        <h1>PDF Embedding CSV Generator</h1>
        <p>Upload a PDF, split it into text chunks, create OpenAI embeddings using LangChain, and download the result as CSV.</p>

        <form onSubmit={handleSubmit}>
          <label>
            PDF file
            <input type="file" accept="application/pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          </label>

          <div className="grid">
            <label>
              Chunk size
              <input type="number" min="200" value={chunkSize} onChange={(e) => setChunkSize(Number(e.target.value))} />
            </label>
            <label>
              Chunk overlap
              <input type="number" min="0" value={chunkOverlap} onChange={(e) => setChunkOverlap(Number(e.target.value))} />
            </label>
          </div>

          <button disabled={loading}>{loading ? 'Processing...' : 'Create embeddings CSV'}</button>
        </form>

        {error && <div className="error">{error}</div>}
        {result && (
          <div className="success">
            <strong>{result.message}</strong>
            <a href={`${API_BASE}${result.download_url}`} download>Download CSV</a>
          </div>
        )}
      </section>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
