import React, { useEffect, useState } from 'react';
import { CheckCircle2, Circle, Loader2 } from 'lucide-react';

const STEPS = [
    'Image Authenticity Forensics',
    'QR Code Scanning',
    'OCR Text Extraction',
    'Deep NLP Content Analysis',
    'Company Registry Validation',
    'Multi-URL Trust Scraping',
    'Contact API Checks (Email/Phone)',
    'Location Verification',
    'ML Text Classification',
    'Overall Risk Aggregation',
];

export default function AgentPipeline({ isAnalyzing }) {
    const [activeStep, setActiveStep] = useState(-1);

    useEffect(() => {
        if (!isAnalyzing) { setActiveStep(-1); return; }
        setActiveStep(0);
        const interval = setInterval(() => {
            setActiveStep(prev => {
                if (prev >= STEPS.length - 1) { clearInterval(interval); return prev; }
                return prev + 1;
            });
        }, 900);
        return () => clearInterval(interval);
    }, [isAnalyzing]);

    if (!isAnalyzing) return null;

    return (
        <div className="card" style={{ marginBottom: '20px' }}>
            <div className="card-header">
                <Loader2 size={15} color="var(--cyan)" style={{ animation: 'spin 1s linear infinite' }} />
                <h3>Agent Running</h3>
            </div>
            <div className="card-body">
                <div className="steps">
                    {STEPS.map((step, i) => (
                        <div
                            key={i}
                            className={`step ${i < activeStep ? 'done' : i === activeStep ? 'active' : ''}`}
                        >
                            <div className="step-dot" />
                            {i < activeStep
                                ? <CheckCircle2 size={14} color="var(--green)" style={{ marginRight: 4 }} />
                                : <Circle size={14} style={{ marginRight: 4, opacity: 0.3 }} />
                            }
                            {step}
                        </div>
                    ))}
                </div>
            </div>
            <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
        </div>
    );
}
