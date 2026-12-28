'use client';

import React from 'react';
import { SunlitShell } from '@/components/SunlitShell';
import { LiveRevenueRelay } from '@/components/LiveRevenueRelay';
import { useBrand } from '@/components/BrandMark';

export default function PlatformPage() {
  const brand = useBrand();
  return (
    <SunlitShell>
      <section className="section">
        <div className="container">
          <div className="eyebrow">{brand.name} Architecture &bull; Closed-Loop Operating System</div>
          <h1 style={{ fontSize: '2.1rem' }}>A Trusted Autonomous Business OS — Built on the Five-Stage Loop</h1>
          <p style={{ maxWidth: 800, fontSize: 15.5 }}>
            {brand.name} combines 16 unified business modules with smart data connectivity and a closed 5-stage loop: Discover &rarr; Baseline &rarr; Prioritise &rarr; Implement &rarr; Verify.
          </p>

          <div className="grid-5" style={{ marginTop: 24, marginBottom: 28 }}>
            {[
              ['01', 'DISCOVER', 'Find measurable lead leakage or margin variance across disconnected spreadsheets.'],
              ['02', 'BASELINE', 'Agree exact baseline window and exclusions before touching operations.'],
              ['03', 'PRIORITISE', 'Rank opportunities by impact, confidence, effort, and time-to-impact.'],
              ['04', 'IMPLEMENT', 'Assign a named owner with 2-Hour Human Takeover & approval gates.'],
              ['05', 'VERIFY', 'Compare actual post-change outcome against the agreed baseline.'],
            ].map(([n, title, desc]) => (
              <div key={n} className="card card-sm">
                <div className="mono" style={{ color: 'var(--indigo)', fontWeight: 700 }}>{n}</div>
                <h3 style={{ fontSize: 16 }}>{title}</h3>
                <p style={{ fontSize: 12.5, margin: 0 }}>{desc}</p>
              </div>
            ))}
          </div>

          <LiveRevenueRelay />

          <div className="card" style={{ marginTop: 24 }}>
            <div className="eyebrow">Five-Layer Trusted Evidence Stack</div>
            <div style={{ display: 'grid', gap: 10 }}>
              {[
                ['1. Data Inputs & Bridge', 'CSV exports, WhatsApp chats, Web forms, and smart zero-config business connectors.'],
                ['2. Normalisation', 'Unified schema across leads, companies, tasks, booking slots, and GST/VAT billing ledgers.'],
                ['3. Intelligence Continuity', 'Multi-provider AI routing with deterministic pricing accuracy (0% price hallucination).'],
                ['4. Action & Control', 'Drag-and-drop Kanban, Visual Workflows, 480px Peek Drawer, 2-Hour Human Takeover, and Contact Masking.'],
                ['5. Value Evidence Ledger', 'Dotted-underline source receipts, activity history, and baseline-verified outcome records.'],
              ].map(([layer, desc]) => (
                <div key={layer} className="evidence-box">
                  <strong>{layer}:</strong> {desc}
                </div>
              ))}
            </div>
          </div>

          <div id="security" className="card" style={{ marginTop: 24 }}>
            <div className="eyebrow">Aegis Shield Zero-Trust Security</div>
            <h3 style={{ marginBottom: 8 }}>Enterprise Tenant Isolation &amp; Anti-Poaching Guard</h3>
            <p style={{ fontSize: 13.5, margin: 0 }}>
              Every tenant workspace runs with strict per-tenant isolation, verified webhook signatures, anti-poaching contact masking for junior reps, and automatic quarantine against malicious input probes.
            </p>
          </div>
        </div>
      </section>
    </SunlitShell>
  );
}
