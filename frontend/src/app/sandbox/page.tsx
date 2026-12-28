'use client';

import React, { useEffect, useState } from 'react';
import { CheckCircle2, Cpu, ShieldCheck } from 'lucide-react';
import { SunlitShell } from '@/components/SunlitShell';
import { apiFetch } from '@/lib/api';

const PRESETS: Record<string, { project: string; content: string; forecast: string; title: string; issue: string; evidence: string; verified: string }> = {
  material: {
    project: 'Apex Sheet Metal — Q4 Margin Audit',
    content: 'Compare CNC job estimates against actual stainless steel sheet purchases, shop-floor scrap logs, and completed batch quantities from our Excel and accounting exports.',
    forecast: '8%–11% variance reduction (Illustrative)',
    title: 'Material Consumption Above Approved Job Estimates',
    issue: '14 completed CNC fabrication batches exceeded estimated sheet consumption by 11.4% on average.',
    evidence: 'Job estimate sheet (12 jobs), purchase invoice ledger, and operator scrap/rework notes.',
    verified: 'Verified -9.2% material variance across 16 comparable jobs (mix-adjusted)',
  },
  dealership: {
    project: 'City Motors — WhatsApp Lead & Test-Drive Pipeline',
    content: 'Connect inbound WhatsApp car inquiries, qualify customer budget and preferred model automatically, book test-drive slots, and alert sales reps for stalled quotes.',
    forecast: '20%–30% faster lead response & higher test-drive show rate (Illustrative)',
    title: 'Slow WhatsApp Replies & Missed Test-Drive Follow-Ups',
    issue: '38% of weekend WhatsApp vehicle inquiries waited over 4 hours for a response.',
    evidence: 'WhatsApp inquiry log, showroom test-drive sheet, and quote follow-up history.',
    verified: 'Verified median WhatsApp reply under 30s & +24% completed test drives',
  },
  realestate: {
    project: 'Horizon Realty — Buyer Matching & Site-Visit Follow-Ups',
    content: 'Automatically adapt CRM fields for locality, property budget, and site-visit slots; reply to WhatsApp listing inquiries and draft stalled-lead follow-ups.',
    forecast: '6–9 hrs/week saved & faster site-visit conversion (Illustrative)',
    title: 'Unqualified Inquiries & Cold Site-Visit Leads',
    issue: 'Brokers spent 9+ hours/week manually asking basic budget and locality questions on WhatsApp.',
    evidence: 'Inbound property portal leads, WhatsApp chat exports, and site-visit calendar.',
    verified: 'Verified 7.5 hrs/week saved & 100% post-visit follow-up completion',
  },
  labour: {
    project: 'Precision Turning Co. — Rush Order & Change Request Review',
    content: 'Analyze quotation-to-completion labour hours, rush freight invoices, and unbilled customer change requests across recurring machine-shop orders.',
    forecast: '4%–6% net job margin recovery (Illustrative)',
    title: 'Unbilled Change Requests & Rush-Order Labour Variance',
    issue: 'Mid-production spec revisions added 18.5 extra setup hours/week without change-order billing.',
    evidence: 'Sales quotes, timecard logs, rush courier invoices, and email revision timestamps.',
    verified: 'Verified +4.8% quote-to-actual margin accuracy over 30-day baseline',
  },
};

export default function SandboxPage() {
  const [presetKey, setPresetKey] = useState('material');
  const [projectName, setProjectName] = useState(PRESETS.material.project);
  const [userContent, setUserContent] = useState(PRESETS.material.content);
  const [bridgeRes, setBridgeRes] = useState<any>(null);
  const [approved, setApproved] = useState(false);
  const [verified, setVerified] = useState(false);
  const [cases, setCases] = useState<any[]>([]);

  async function runBridge(proj = projectName, content = userContent) {
    const res = await apiFetch('/api/v1/auto-mcp', {
      method: 'POST',
      body: JSON.stringify({ project_name: proj, user_content: content, csv_headers: [] }),
    });
    setBridgeRes(res);
  }

  async function loadCases() {
    try {
      const rows = await apiFetch('/api/v1/cases');
      setCases(rows);
    } catch {
      // Ignore
    }
  }

  useEffect(() => {
    runBridge();
    loadCases();
  }, []);

  function selectPreset(k: string) {
    setPresetKey(k);
    setProjectName(PRESETS[k].project);
    setUserContent(PRESETS[k].content);
    setApproved(false);
    setVerified(false);
    runBridge(PRESETS[k].project, PRESETS[k].content);
  }

  async function persistCase() {
    const p = PRESETS[presetKey];
    await apiFetch('/api/v1/cases', {
      method: 'POST',
      body: JSON.stringify({
        title: p.title,
        sector_key: presetKey === 'dealership' || presetKey === 'realestate' ? presetKey : 'manufacturing',
        issue: p.issue,
        evidence: p.evidence,
        forecast_value: 185000,
        forecast_label: p.forecast,
        mcp_mounted: (bridgeRes?.mounted || []).map((m: any) => m.id),
      }),
    });
    loadCases();
  }

  const activeCase = PRESETS[presetKey];

  return (
    <SunlitShell>
      <section className="section">
        <div className="container">
          <div
            className="card"
            style={{
              padding: 24,
              marginBottom: 24,
              borderColor: 'var(--border-strong)',
              background: 'linear-gradient(135deg, var(--indigo-soft) 0%, var(--bg-surface) 65%, var(--emerald-soft) 100%)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: 16,
            }}
          >
            <div style={{ maxWidth: 680 }}>
              <div className="eyebrow" style={{ color: 'var(--emerald)', marginBottom: 4 }}>
                <ShieldCheck size={14} /> Free Live Sandbox (No Payment Required)
              </div>
              <h1 style={{ fontSize: 'clamp(1.5rem, 2.8vw, 2.1rem)', margin: '0 0 6px' }}>
                Explore Profibuis Risk-Free Before You Switch
              </h1>
              <p style={{ margin: 0, fontSize: 14, color: 'var(--ink-secondary)' }}>
                Built for teams moving off Manual Spreadsheets &amp; Legacy Per-Seat Software. Test Profibuis Bridge™ connectors, Opportunity Cases, and isolated staging—zero card required.
              </p>
            </div>
            <div className="pill-group">
              <a href="/dashboard" className="btn btn-primary btn-sm">
                Open Pre-Seeded Workspace
              </a>
              <a href="/onboarding?intent=trial" className="btn btn-secondary btn-sm">
                Configure My Sector (60s)
              </a>
            </div>
          </div>

          <div className="eyebrow"><Cpu size={14} /> Profibuis Bridge™ &amp; Opportunity Case Sandbox™</div>
          <h1 style={{ fontSize: '2rem' }}>Zero-Config Business Connector &amp; Opportunity Ledger</h1>
          <p style={{ maxWidth: 780, fontSize: 15 }}>
            Describe your CRM or operational workflow below. Profibuis Bridge™ inspects your business context, attaches only least-privilege data connectors, and builds an auditable Opportunity Case.
          </p>

          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 18 }}>
            {Object.entries(PRESETS).map(([k, val]) => (
              <button
                key={k}
                type="button"
                className={`btn btn-sm ${presetKey === k ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => selectPreset(k)}
              >
                {val.project.split('—')[0]}
              </button>
            ))}
          </div>

          <div className="grid-2" style={{ alignItems: 'start' }}>
            <div className="card">
              <div className="eyebrow">Step 1 &bull; Business &amp; Workflow Context</div>
              <label style={{ display: 'block', fontSize: 12.5, fontWeight: 600 }}>Project / Workspace Name</label>
              <input className="input" value={projectName} onChange={(e) => setProjectName(e.target.value)} style={{ marginBottom: 12, marginTop: 4 }} />
              <label style={{ display: 'block', fontSize: 12.5, fontWeight: 600 }}>Operational Context</label>
              <textarea className="textarea" rows={4} value={userContent} onChange={(e) => setUserContent(e.target.value)} style={{ marginBottom: 12, marginTop: 4 }} />
              <div style={{ display: 'flex', gap: 8 }}>
                <button type="button" className="btn btn-primary btn-sm" onClick={() => runBridge()}>
                  Connect via Profibuis Bridge™
                </button>
                <button type="button" className="btn btn-secondary btn-sm" onClick={persistCase}>
                  Save Opportunity Case
                </button>
              </div>
            </div>

            <div className="card">
              <div className="eyebrow">Step 2 &bull; Connected Capabilities</div>
              {bridgeRes && (
                <div style={{ display: 'grid', gap: 8 }}>
                  <div className="evidence-box">
                    Automatically enabled <strong>{bridgeRes.mounted_count}</strong> scoped connector(s); skipped{' '}
                    <strong>{bridgeRes.skipped_count}</strong> unneeded module(s).
                  </div>
                  {(bridgeRes.mounted || []).map((srv: any) => (
                    <div key={srv.id} className="card card-sm" style={{ background: 'var(--emerald-soft)', borderColor: 'var(--border-strong)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <strong style={{ fontSize: 13 }}>{srv.id.replace('mcp://', '').replace(/-/g, ' ').toUpperCase()}</strong>
                        <span className="pill pill-emerald">CONNECTED</span>
                      </div>
                      <div style={{ fontSize: 12, marginTop: 4 }}>{srv.description}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="card" style={{ marginTop: 20 }}>
            <div className="eyebrow">Step 3 &bull; Profibuis Command™ Opportunity Case</div>
            <h3>{activeCase.title}</h3>
            <div className="grid-3" style={{ marginTop: 12 }}>
              <div className="evidence-box">
                <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Forecasted Opportunity</div>
                <strong>{activeCase.forecast}</strong>
                <div style={{ fontSize: 12, marginTop: 6 }}>{activeCase.issue}</div>
              </div>
              <div className="evidence-box">
                <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Human Approval Gate</div>
                <strong>{approved ? 'Approved by Owner' : 'Pending Human Review'}</strong>
                <div style={{ marginTop: 8 }}>
                  <button type="button" className="btn btn-primary btn-sm" onClick={() => setApproved(true)}>
                    <ShieldCheck size={14} /> Approve Intervention
                  </button>
                </div>
              </div>
              <div className="evidence-box">
                <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Verified Result vs Baseline</div>
                <strong>{verified ? activeCase.verified : 'Not Yet Measured'}</strong>
                <div style={{ marginTop: 8 }}>
                  <button type="button" className="btn btn-secondary btn-sm" disabled={!approved} onClick={() => setVerified(true)}>
                    <CheckCircle2 size={14} /> Verify 30-Day Outcome
                  </button>
                </div>
              </div>
            </div>
          </div>

          {cases.length > 0 && (
            <div className="card" style={{ marginTop: 20 }}>
              <div className="eyebrow">Saved Opportunity Cases</div>
              {cases.map((c) => (
                <div key={c.id} className="evidence-box" style={{ marginBottom: 8 }}>
                  <strong>{c.title}</strong> &bull; <span className="pill pill-indigo">{c.status}</span> &bull; {c.forecast_label}
                </div>
              ))}
            </div>
          )}
        </div>
      </section>
    </SunlitShell>
  );
}
