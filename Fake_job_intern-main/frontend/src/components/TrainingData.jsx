import React, { useState, useEffect } from 'react';

function TrainingData() {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(true);
    const [training, setTraining] = useState(false);
    const [message, setMessage] = useState('');

    const loadData = async () => {
        setLoading(true);
        try {
            const res = await fetch('http://localhost:8000/training-data');
            if (res.ok) {
                const json = await res.json();
                setData(json.data || []);
            }
        } catch (e) {
            console.error(e);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadData();
    }, []);

    const handleTrain = async () => {
        setTraining(true);
        setMessage('Training model on ' + data.length + ' samples...');
        try {
            const res = await fetch('http://localhost:8000/train', { method: 'POST' });
            const result = await res.json();
            if (result.status === 'success') {
                setMessage('✅ ' + result.message);
            } else {
                setMessage('❌ Error: ' + result.message);
            }
        } catch (e) {
            setMessage('❌ Request failed: ' + e.message);
        } finally {
            setTraining(false);
        }
    };

    return (
        <div style={{ paddingTop: 40 }}>
            {/* Header row */}
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 24 }}>
                <div>
                    <h2 style={{ fontWeight: 700, fontSize: '1.4rem' }}>ML Training Database</h2>
                    <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', marginTop: 3 }}>
                        View extracted texts and their labels. The AI automatically trains itself on this table.
                    </p>
                </div>
                <div style={{ textAlign: 'right' }}>
                    <button
                        className="btn btn-primary"
                        onClick={handleTrain}
                        disabled={training}
                        style={{ marginBottom: 8 }}
                    >
                        {training ? 'Training...' : 'Retrain ML Model Now'}
                    </button>
                    {message && <div style={{ fontSize: '0.8rem', color: message.includes('✅') ? 'var(--green)' : 'var(--red)' }}>{message}</div>}
                </div>
            </div>

            {loading ? (
                <p>Loading table...</p>
            ) : (
                <div className="card" style={{ overflowX: 'auto', maxHeight: '60vh', overflowY: 'auto' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                        <thead style={{ position: 'sticky', top: 0, backgroundColor: 'var(--bg-lighter)', zIndex: 1, borderBottom: '1px solid var(--border)' }}>
                            <tr>
                                <th style={{ padding: '12px', textAlign: 'left', width: '60px' }}>Row</th>
                                <th style={{ padding: '12px', textAlign: 'left' }}>Extracted Text Segment</th>
                                <th style={{ padding: '12px', textAlign: 'left', width: '100px' }}>Risk Score</th>
                                <th style={{ padding: '12px', textAlign: 'left', width: '80px' }}>ML Label</th>
                            </tr>
                        </thead>
                        <tbody>
                            {data.map((row, i) => (
                                <tr key={i} style={{ borderBottom: '1px solid var(--border)' }}>
                                    <td style={{ padding: '12px', color: 'var(--text-muted)' }}>{i + 1}</td>
                                    <td style={{ padding: '12px', maxWidth: '500px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }} title={row.text}>
                                        {row.text}
                                    </td>
                                    <td style={{ padding: '12px', fontWeight: 'bold', color: row.risk_score >= 50 ? 'var(--red)' : 'var(--green)' }}>
                                        {row.risk_score}
                                    </td>
                                    <td style={{ padding: '12px' }}>
                                        <span style={{
                                            padding: '4px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600,
                                            backgroundColor: row.label === 'fake' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(16, 185, 129, 0.1)',
                                            color: row.label === 'fake' ? 'var(--red)' : 'var(--green)'
                                        }}>
                                            {row.label}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                            {data.length === 0 && (
                                <tr>
                                    <td colSpan={4} style={{ padding: '24px', textAlign: 'center', color: 'var(--text-muted)' }}>
                                        No training data found. Upload images to automatically populate this table!
                                    </td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                </div>
            )}
        </div>
    );
}

export default TrainingData;
