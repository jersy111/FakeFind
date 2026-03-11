import React, { useRef, useState } from 'react';
import { Upload, Image as ImageIcon, X } from 'lucide-react';

export default function UploadSection({ onUpload }) {
    const inputRef = useRef(null);
    const [dragOver, setDragOver] = useState(false);
    const [selected, setSelected] = useState([]);

    const handleFiles = (files) => {
        const arr = Array.from(files);
        setSelected(arr);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setDragOver(false);
        handleFiles(e.dataTransfer.files);
    };

    const handleAnalyze = () => {
        if (selected.length > 0) onUpload(selected);
    };

    return (
        <div style={{ marginBottom: '80px' }}>
            {/* Drop Zone */}
            <div
                className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
                onClick={() => inputRef.current?.click()}
                onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleDrop}
            >
                <input
                    ref={inputRef}
                    type="file"
                    accept="image/*"
                    multiple
                    style={{ display: 'none' }}
                    onChange={(e) => handleFiles(e.target.files)}
                />
                <div className="upload-icon">
                    <Upload size={24} />
                </div>
                <h3>Drop job poster images here</h3>
                <p style={{ marginTop: '6px' }}>or click to browse — JPEG, PNG, WebP supported</p>
            </div>

            {/* Selected File Previews */}
            {selected.length > 0 && (
                <div style={{ marginBottom: '16px' }}>
                    <p className="section-title" style={{ marginBottom: '10px' }}>Selected files</p>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                        {selected.map((f, i) => (
                            <div key={i} className="chip chip-blue">
                                <ImageIcon size={12} /> {f.name}
                                <button
                                    onClick={(e) => { e.stopPropagation(); setSelected(s => s.filter((_, j) => j !== i)); }}
                                    style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit', lineHeight: 0, marginLeft: '2px' }}
                                >
                                    <X size={11} />
                                </button>
                            </div>
                        ))}
                    </div>
                </div>
            )}

            {/* Analyze Button */}
            <div style={{ display: 'flex', justifyContent: 'center', marginTop: '20px' }}>
                <button
                    className="btn btn-primary"
                    disabled={selected.length === 0}
                    onClick={handleAnalyze}
                    style={{ opacity: selected.length === 0 ? 0.4 : 1, fontSize: '1rem', padding: '13px 36px' }}
                >
                    <Upload size={16} />
                    Analyze {selected.length > 0 ? `${selected.length} image${selected.length > 1 ? 's' : ''}` : 'Image'}
                </button>
            </div>
        </div>
    );
}
