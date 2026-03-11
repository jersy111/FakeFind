import React, { useEffect, useRef } from 'react';
import {
    AlertTriangle, ShieldCheck, AlertCircle,
    Mail, Globe, MapPin, BrainCircuit, FileText, Activity, Image, Building, QrCode
} from 'lucide-react';

function getRisk(score) {
    if (score >= 60) return 'fake';
    if (score >= 30) return 'medium';
    return 'real';
}

function getColor(type) {
    return type === 'fake' ? 'var(--red)' : type === 'medium' ? 'var(--yellow)' : 'var(--green)';
}

function RiskBar({ label, icon, value, max = 60 }) {
    const pct = Math.min((value / max) * 100, 100);
    const color = value > 15 ? 'var(--red)' : value > 0 ? 'var(--yellow)' : 'var(--green)';
    return (
        <div className="risk-row">
            <div className="risk-row-label">
                {icon} {label}
            </div>
            <div className="risk-track">
                <div className="risk-fill" style={{ width: `${pct}%`, background: color }} />
            </div>
            <div className="risk-val" style={{ color }}>{value}</div>
        </div>
    );
}

function Reason({ text }) {
    const lower = text.toLowerCase();
    const good = lower.includes('verified') || lower.includes('valid') || lower.includes('legit') || lower.includes('has mx');
    const info = lower.includes('skipping') || lower.includes('fallback') || lower.includes('no location');
    const type = good ? 'good' : info ? 'info' : 'bad';
    return (
        <div className={`reason-item ${type}`}>
            <div className={`reason-dot ${type}`} />
            <span>{text}</span>
        </div>
    );
}

export default function ResultPanel({ result }) {
    if (!result || result.error) {
        return (
            <div className="card">
                <div className="card-body" style={{ color: 'var(--red)', fontSize: '0.9rem' }}>
                    ⚠ {result?.error || 'Analysis failed. Please try again.'}
                </div>
            </div>
        );
    }

    const score = result.final_score || 0;
    const riskType = getRisk(score);
    const color = getColor(riskType);

    const verdictMeta = {
        fake: { icon: '🚨', title: 'High Risk — Likely Scam', sub: 'This job post shows strong indicators of fraud.' },
        medium: { icon: '⚠️', title: 'Medium Risk — Proceed Carefully', sub: 'Some suspicious signals detected. Verify before applying.' },
        real: { icon: '✅', title: 'Low Risk — Looks Legitimate', sub: 'No major red flags found. Still verify independently.' },
    }[riskType];

    return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>

            {/* ── Verdict Banner ────────────────────── */}
            <div className={`verdict-banner ${riskType}`}>
                <div className="verdict-label">
                    <div className={`verdict-icon ${riskType}`} style={{ fontSize: '1.4rem' }}>
                        {verdictMeta.icon}
                    </div>
                    <div>
                        <div className={`verdict-title ${riskType}`}>{verdictMeta.title}</div>
                        <div className="verdict-sub">{verdictMeta.sub}</div>
                    </div>
                </div>
                <div className="score-bubble">
                    <div className={`score-number ${riskType}`}>{Math.round(score)}</div>
                    <div className="score-label">Risk Score</div>
                </div>
            </div>

            {/* ── Risk Breakdown + Meta Grid ────────── */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '14px' }}>

                {/* Risk Breakdown */}
                <div className="card">
                    <div className="card-header">
                        <Activity size={14} color="var(--cyan)" />
                        <h3>Risk Breakdown</h3>
                    </div>
                    <div className="card-body">
                        <RiskBar icon={<Image size={13} />} label="Image Auth" value={result.image_risk || 0} max={50} />
                        <RiskBar icon={<FileText size={13} />} label="Content" value={result.content_risk || 0} max={60} />
                        <RiskBar icon={<Building size={13} />} label="Company" value={result.company_risk || 0} max={60} />
                        <RiskBar icon={<Globe size={13} />} label="Domain/Web" value={result.domain_risk || 0} max={60} />
                        <RiskBar icon={<Mail size={13} />} label="Contact" value={result.email_risk || 0} max={100} />
                        <RiskBar icon={<MapPin size={13} />} label="Location" value={result.location_risk || 0} max={30} />
                        <RiskBar icon={<BrainCircuit size={13} />} label="ML Model" value={result.ml_risk || 0} max={50} />
                    </div>
                </div>

                {/* Metadata */}
                <div className="card">
                    <div className="card-header">
                        <FileText size={14} color="var(--cyan)" />
                        <h3>Extracted Data</h3>
                    </div>
                    <div className="card-body" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                        {/* ML label */}
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                            <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>ML Prediction</span>
                            <span className={`chip ${result.ml_label === 'fake' ? 'chip-red' : 'chip-green'}`}>
                                {result.ml_label || 'unknown'}
                            </span>
                        </div>
                        <div className="divider" />
                        {/* Location */}
                        <div>
                            <p className="section-title">Location</p>
                            <span style={{ fontSize: '0.88rem', color: result.location ? 'var(--text)' : 'var(--text-muted)' }}>
                                {result.location || 'Not detected'}
                            </span>
                        </div>
                        {/* Emails */}
                        <div>
                            <p className="section-title">Emails</p>
                            {result.emails?.length > 0
                                ? <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px' }}>
                                    {result.emails.map((e, i) => <span key={i} className="chip chip-blue"><Mail size={10} />{e}</span>)}
                                </div>
                                : <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>None found</span>
                            }
                        </div>
                        {/* URLs */}
                        <div>
                            <p className="section-title">URLs</p>
                            {result.urls?.length > 0
                                ? <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                                    {result.urls.map((u, i) => (
                                        <a key={i} href={u} target="_blank" rel="noreferrer"
                                            className="chip chip-gray"
                                            style={{ textDecoration: 'none', display: 'inline-flex', width: 'fit-content' }}>
                                            <Globe size={10} />
                                            <span style={{ maxWidth: 160, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{u}</span>
                                        </a>
                                    ))}
                                </div>
                                : <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>None found</span>
                            }
                        </div>
                        {/* QR Data */}
                        {result.qr_data && (
                            <div>
                                <div className="divider" style={{ margin: '8px 0' }} />
                                <p className="section-title">QR Link</p>
                                <a href={result.qr_data} target="_blank" rel="noreferrer"
                                    className="chip chip-purple"
                                    style={{ textDecoration: 'none', display: 'inline-flex', width: 'fit-content' }}>
                                    <QrCode size={10} />
                                    <span style={{ maxWidth: 160, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{result.qr_data}</span>
                                </a>
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* ── OCR Text ─────────────────────────── */}
            {result.text && (
                <div className="card">
                    <div className="card-header">
                        <FileText size={14} color="var(--cyan)" />
                        <h3>Extracted OCR Text</h3>
                    </div>
                    <div className="card-body">
                        <p className="ocr-text">{result.text}</p>
                    </div>
                </div>
            )}

            {/* ── Reasons ──────────────────────────── */}
            {result.reasons?.length > 0 && (
                <div className="card">
                    <div className="card-header">
                        <AlertCircle size={14} color="var(--cyan)" />
                        <h3>Agent Reasoning Log</h3>
                    </div>
                    <div className="card-body">
                        {result.reasons.map((r, i) => <Reason key={i} text={r} />)}
                    </div>
                </div>
            )}
        </div>
    );
}
