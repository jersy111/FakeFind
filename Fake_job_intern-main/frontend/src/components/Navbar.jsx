import React from 'react';
import { ShieldAlert } from 'lucide-react';

export default function Navbar() {
    return (
        <nav className="navbar">
            <div className="navbar-inner">
                <a href="/" className="brand">
                    <div className="brand-icon">
                        <ShieldAlert size={16} color="#0f1117" />
                    </div>
                    FakeFind
                    <span className="brand-tag">AI Detection</span>
                </a>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    Agentic Pipeline • Auto-Analysis
                </span>
            </div>
        </nav>
    );
}
