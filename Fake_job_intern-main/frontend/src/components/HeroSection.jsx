import React from 'react';
import { Upload, Zap, Globe, MapPin, Shield } from 'lucide-react';

const features = [
    { icon: <Zap size={15} />, label: 'OCR Text Extraction' },
    { icon: <Globe size={15} />, label: 'Domain & URL Analysis' },
    { icon: <MapPin size={15} />, label: 'Location Verification' },
    { icon: <Shield size={15} />, label: 'ML Risk Scoring' },
];

export default function HeroSection() {
    return (
        <section className="hero">
            <div className="hero-pill">
                <Zap size={11} /> Fully Automated AI Agent
            </div>
            <h1>
                Detect Fake Jobs &<br />
                <span>Internship Scams</span>
            </h1>
            <p>
                Upload a job/internship poster image. Our agentic AI automatically extracts text,
                checks emails, URLs, location, and uses ML to calculate a risk score.
            </p>
            <div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: '10px', marginTop: '28px' }}>
                {features.map((f, i) => (
                    <span key={i} className="chip chip-blue">
                        {f.icon} {f.label}
                    </span>
                ))}
            </div>
        </section>
    );
}
