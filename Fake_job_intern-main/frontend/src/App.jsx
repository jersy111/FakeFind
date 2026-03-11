import React, { useState } from 'react';
import Navbar from './components/Navbar';
import HeroSection from './components/HeroSection';
import UploadSection from './components/UploadSection';
import ResultPanel from './components/ResultPanel';
import AgentPipeline from './components/AgentPipeline';
import TrainingData from './components/TrainingData';
import './index.css';

function App() {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [results, setResults] = useState(null);
  const [previews, setPreviews] = useState([]);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('scan');

  const handleUpload = async (files) => {
    // Generate image previews
    setPreviews(files.map(f => ({ name: f.name, url: URL.createObjectURL(f) })));
    setIsAnalyzing(true);
    setResults(null);
    setError(null);

    const formData = new FormData();
    files.forEach(f => formData.append('files', f));

    try {
      const res = await fetch('http://localhost:8000/upload-multiple/', {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) throw new Error(`Server error: ${res.status}`);
      const data = await res.json();
      setResults(data.results);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleReset = () => {
    setResults(null);
    setPreviews([]);
    setError(null);
  };

  const showLanding = !isAnalyzing && !results && !error;

  return (
    <div className="app">
      <Navbar />

      <main style={{ flex: 1, paddingBottom: 80 }}>
        <div className="container">

          {/* ── Tabs ── */}
          <div style={{ display: 'flex', gap: 20, marginBottom: 30, borderBottom: '1px solid var(--border)' }}>
            <button
              onClick={() => setActiveTab('scan')}
              style={{ padding: '10px 0', border: 'none', background: 'transparent', color: activeTab === 'scan' ? 'var(--text)' : 'var(--text-muted)', borderBottom: activeTab === 'scan' ? '2px solid var(--accent)' : '2px solid transparent', cursor: 'pointer', fontWeight: 600, fontSize: '1rem' }}
            >
              Scan Image
            </button>
            <button
              onClick={() => setActiveTab('training')}
              style={{ padding: '10px 0', border: 'none', background: 'transparent', color: activeTab === 'training' ? 'var(--text)' : 'var(--text-muted)', borderBottom: activeTab === 'training' ? '2px solid var(--accent)' : '2px solid transparent', cursor: 'pointer', fontWeight: 600, fontSize: '1rem' }}
            >
              ML Training Database
            </button>
          </div>

          {/* ── Training Data View ── */}
          {activeTab === 'training' && <TrainingData />}

          {/* ── Landing ── */}
          {activeTab === 'scan' && showLanding && (
            <>
              <HeroSection />
              <UploadSection onUpload={handleUpload} />
            </>
          )}

          {/* ── Analyzing / Results ── */}
          {activeTab === 'scan' && !showLanding && (
            <div style={{ paddingTop: 40 }}>

              {/* Header row */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24 }}>
                <div>
                  <h2 style={{ fontWeight: 700, fontSize: '1.4rem' }}>
                    {isAnalyzing ? 'Analyzing…' : 'Analysis Complete'}
                  </h2>
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: 3 }}>
                    {isAnalyzing
                      ? 'The agentic AI is running all pipeline steps automatically.'
                      : `${results?.length || 0} image(s) processed.`}
                  </p>
                </div>
                {!isAnalyzing && (
                  <button className="btn btn-outline" onClick={handleReset}>
                    ← Scan New Image
                  </button>
                )}
              </div>

              {/* Two-column: preview | results */}
              <div style={{ display: 'grid', gridTemplateColumns: 'minmax(220px, 280px) 1fr', gap: 20, alignItems: 'start' }}>

                {/* Left — image previews */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                  {previews.map((p, i) => (
                    <div key={i} className="card">
                      <div className="card-header" style={{ padding: '12px 14px' }}>
                        <h3 style={{ fontSize: '0.78rem' }}>{p.name}</h3>
                      </div>
                      <img
                        src={p.url}
                        alt={p.name}
                        style={{ width: '100%', display: 'block', borderRadius: '0 0 14px 14px', maxHeight: 280, objectFit: 'cover' }}
                      />
                    </div>
                  ))}
                </div>

                {/* Right — agent steps + results */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                  <AgentPipeline isAnalyzing={isAnalyzing} />

                  {error && (
                    <div className="card">
                      <div className="card-body" style={{ color: 'var(--red)', fontSize: '0.9rem' }}>
                        ⚠ {error}
                      </div>
                    </div>
                  )}

                  {results && results.map((r, i) => (
                    <ResultPanel key={i} result={r} />
                  ))}
                </div>
              </div>

            </div>
          )}

        </div>
      </main>
    </div>
  );
}

export default App;
