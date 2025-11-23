'use client';
import { useState } from 'react';
import axios from 'axios';

export default function HomePage() {
  const [file, setFile] = useState(null);
  const [fileId, setFileId] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000';

  async function handleUpload() {
    setError(null);
    if (!file) { setError('Choose a PDF first.'); return; }
    try {
      const formData = new FormData();
      formData.append('file', file);
      const up = await axios.post(`${API_BASE}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setFileId(up.data.fileId);
    } catch (e) {
      setError(e?.response?.data?.detail || 'Upload failed');
    }
  }

  async function handleProcess() {
    if (!fileId) { setError('Upload first.'); return; }
    setLoading(true); setError(null);
    try {
      await axios.post(`${API_BASE}/process/${fileId}`);
      const res = await axios.get(`${API_BASE}/summary/${fileId}`);
      setSummary(res.data);
    } catch (e) {
      setError(e?.response?.data?.detail || 'Process failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{marginTop:24}}>
      <div style={{display:'grid', gap:12}}>
        <input type="file" accept="application/pdf" onChange={e=>setFile(e.target.files?.[0])} />
        <div style={{display:'flex', gap:12}}>
          <button onClick={handleUpload}>1) Upload</button>
          <button onClick={handleProcess} disabled={!fileId || loading}>
            2) {loading ? 'Processing...' : 'Summarize'}
          </button>
        </div>

        {fileId && <p>File ID: <code>{fileId}</code></p>}
        {error && <p style={{color:'crimson'}}>{error}</p>}

        {summary && (
          <div style={{display:'grid', gap:16, marginTop:24}}>
            <section>
              <h2>Key Points</h2>
              <ul>
                {summary.keyPoints?.map((k,i)=>(<li key={i}>{k}</li>))}
              </ul>
            </section>
            <section>
              <h2>Definitions</h2>
              <ul>
                {summary.definitions?.map((d,i)=>(<li key={i}><b>{d.Term || d.term}:</b> {d.Definition || d.definition}</li>))}
              </ul>
            </section>
            <section>
              <h2>Five‑mark Answers</h2>
              {summary.fiveMarks?.map((p,i)=>(<p key={i}>{p}</p>))}
            </section>
          </div>
        )}
      </div>
    </main>
  );
}
