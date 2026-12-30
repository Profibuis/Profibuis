'use client';

import React from 'react';
import Link from 'next/link';
import { SunlitShell } from '@/components/SunlitShell';
import { useBrand } from '@/components/BrandMark';

const LIVE_ITEMS = [
  {
    name: 'Public Web Frontend (profibuis.com)',
    status: 'LIVE',
    detail: 'Hosted with HTTPS, TLS 1.3, HSTS, and automated deployments from GitHub main.',
  },
  {
    name: 'Legal & Trust Pages',
    status: 'LIVE',
    detail: 'Terms of Service (/terms), Privacy Policy (/privacy), and Refund & Cancellation (/refunds).',
  },
  {
    name: 'Email Forwarding (support@profibuis.com)',
    status: 'LIVE',
    detail: 'Receive/forward routing active via Cloudflare Email Routing (MX, SPF, DKIM, DMARC).',
  },
  {
    name: 'Automated CI Checks',
    status: 'LIVE',
    detail: 'GitHub Actions runs Python compileall, pytest, and the Next.js static build on pushes to main and pull requests targeting main.',
  },
];

const PENDING_ITEMS = [
  {
    name: 'Production Backend & PostgreSQL Migration',
    status: 'PENDING COMPUTE',
    detail: 'The current application runtime uses an embedded relational database on a single host. PostgreSQL schema files are not connected to the application database adapter yet. The Docker Compose package now reflects the SQLite runtime; no paid server or Render deployment has been activated.',
  },
  {
    name: 'Self-Hosted GPU Worker (Morph & Large LLMs)',
    status: 'PENDING HARDWARE',
    detail: 'Open-weight model manifest uses Apache-2.0 / MIT candidates only. No fake images or paid AI APIs are used when GPU workers are absent.',
  },
  {
    name: 'Live Subscription Payments',
    status: 'DISABLED',
    detail: 'Client-side invoice completion is blocked (HTTP 403). Live checkout stays disabled until verified server-side webhook integration and merchant KYC are complete.',
  },
];

const AGENTS = [
  { name: 'Morph', role: 'Image Generation & Editing', state: 'Durable job queue ready (needs GPU worker)' },
  { name: 'Scout', role: 'Lead Discovery & Website Audit', state: 'Backend SQL module (pending live server)' },
  { name: 'Concierge', role: '24/7 Inquiry Qualification', state: 'Rule engine + optional self-hosted LLM' },
  { name: 'Studio', role: 'QR Pamphlet & Layout Composition', state: 'Deterministic Pillow / ReportLab renderer' },
  { name: 'Command', role: 'Executive Command Centre', state: 'Workspace dashboard UI & API' },
  { name: 'Bridge', role: 'CSV Migration & Integrations', state: 'Deterministic CSV normalizer' },
  { name: 'Aegis', role: 'Security, Consent & Privacy Shield', state: 'Middleware, opt-out & webhook guards' },
  { name: 'Ledger', role: 'Flat-Tier Billing & Tax PDFs', state: 'Live checkout disabled pending provider' },
  { name: 'Retain', role: 'Deal Decay & Human Takeover', state: 'SQL-backed takeover & sweep' },
  { name: 'Pulse', role: 'Digital Twin & Revenue Signals', state: 'Illustrative simulation (clearly disclosed)' },
  { name: 'Sandbox', role: 'Isolated Staging & QA Mode', state: 'Workspace isolation flag' },
  { name: 'Analyst', role: 'OLAP & Guarded NL-to-SQL Reports', state: 'Read-only guarded SQL analytics' },
];

function badgeStyle(status: string): React.CSSProperties {
  if (status === 'LIVE') {
    return { background: 'rgba(16,185,129,0.16)', color: '#34D399', border: '1px solid rgba(16,185,129,0.35)' };
  }
  if (status === 'DISABLED') {
    return { background: 'rgba(239,68,68,0.14)', color: '#FCA5A5', border: '1px solid rgba(239,68,68,0.35)' };
  }
  return { background: 'rgba(245,158,11,0.14)', color: '#FCD34D', border: '1px solid rgba(245,158,11,0.35)' };
}

export default function StatusPage() {
  const brand = useBrand();

  return (
    <SunlitShell>
      <section className="section">
        <div className="container" style={{ maxWidth: 980 }}>
          <div className="eyebrow">Open-Source Architecture &bull; Platform Transparency</div>
          <h1 style={{ fontSize: '2.1rem', marginBottom: 8 }}>{brand.name} Platform Transparency &amp; Status</h1>
          <p style={{ color: 'var(--ink-secondary)', fontSize: 15, maxWidth: 760, marginBottom: 28 }}>
            Honest status of what is currently live, what runs on open-source self-hostable infrastructure, and what
            is awaiting dedicated backend compute or verification. No simulated metrics or paid AI APIs are hidden
            behind this page.
          </p>

          <p style={{ color: 'var(--ink-muted)', fontSize: 12.5, marginBottom: 18 }}>
            Status labels below describe the recorded deployment state and do not continuously probe service availability.
          </p>
          <h2 style={{ fontSize: '1.25rem', marginBottom: 12 }}>Currently Live</h2>
          <div className="grid-2" style={{ marginBottom: 28 }}>
            {LIVE_ITEMS.map((item) => (
              <div className="card" key={item.name} style={{ display: 'grid', gap: 8 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
                  <strong style={{ fontSize: 14.5 }}>{item.name}</strong>
                  <span style={{ ...badgeStyle(item.status), padding: '3px 9px', borderRadius: 999, fontSize: 11, fontWeight: 700, whiteSpace: 'nowrap' }}>
                    {item.status}
                  </span>
                </div>
                <p style={{ margin: 0, fontSize: 13.5, color: 'var(--ink-secondary)', lineHeight: 1.55 }}>{item.detail}</p>
              </div>
            ))}
          </div>

          <h2 style={{ fontSize: '1.25rem', marginBottom: 12 }}>Pending Resources &amp; Deliberately Disabled</h2>
          <div style={{ display: 'grid', gap: 12, marginBottom: 32 }}>
            {PENDING_ITEMS.map((item) => (
              <div className="card" key={item.name} style={{ display: 'grid', gap: 6 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                  <strong style={{ fontSize: 14.5 }}>{item.name}</strong>
                  <span style={{ ...badgeStyle(item.status), padding: '3px 9px', borderRadius: 999, fontSize: 11, fontWeight: 700, whiteSpace: 'nowrap' }}>
                    {item.status}
                  </span>
                </div>
                <p style={{ margin: 0, fontSize: 13.5, color: 'var(--ink-secondary)', lineHeight: 1.55 }}>{item.detail}</p>
              </div>
            ))}
          </div>

          <h2 style={{ fontSize: '1.25rem', marginBottom: 12 }}>12 Canonical Agent Identities</h2>
          <div className="card" style={{ overflowX: 'auto', marginBottom: 24 }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13.5 }}>
              <thead>
                <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--border-hairline)' }}>
                  <th style={{ padding: '10px 8px' }}>Agent</th>
                  <th style={{ padding: '10px 8px' }}>Responsibility</th>
                  <th style={{ padding: '10px 8px' }}>Honest Implementation State</th>
                </tr>
              </thead>
              <tbody>
                {AGENTS.map((a) => (
                  <tr key={a.name} style={{ borderBottom: '1px solid var(--border-hairline)' }}>
                    <td style={{ padding: '9px 8px', fontWeight: 700 }}>{a.name}</td>
                    <td style={{ padding: '9px 8px', color: 'var(--ink-secondary)' }}>{a.role}</td>
                    <td style={{ padding: '9px 8px', color: 'var(--ink-muted)' }}>{a.state}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, fontSize: 13.5 }}>
            <Link href="/terms" style={{ color: 'var(--indigo)' }}>Terms of Service</Link>
            <Link href="/privacy" style={{ color: 'var(--indigo)' }}>Privacy Policy</Link>
            <Link href="/refunds" style={{ color: 'var(--indigo)' }}>Refund &amp; Cancellation</Link>
            <a href="https://github.com/Profibuis/Profibuis" target="_blank" rel="noreferrer" style={{ color: 'var(--indigo)' }}>
              GitHub Repository
            </a>
          </div>
        </div>
      </section>
    </SunlitShell>
  );
}
