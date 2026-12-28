'use client';

import React, { useState } from 'react';
import { SunlitShell } from '@/components/SunlitShell';
import { useBrand } from '@/components/BrandMark';
import { apiFetch } from '@/lib/api';

export default function AboutPage() {
  const brand = useBrand();
  const [name, setName] = useState('');
  const [company, setCompany] = useState('');
  const [role, setRole] = useState('Owner / Managing Director');
  const [pkg, setPkg] = useState('14-Day Live Pilot Trial (₹999 / $19)');
  const [note, setNote] = useState('');
  const [status, setStatus] = useState('');

  async function submitPilot(e: React.FormEvent) {
    e.preventDefault();
    const res = await apiFetch('/api/v1/pilot-requests', {
      method: 'POST',
      body: JSON.stringify({
        name,
        company,
        role,
        package_choice: pkg,
        workflow_note: note,
      }),
    });
    setStatus(res.message);
    setName('');
    setCompany('');
    setNote('');
  }

  return (
    <SunlitShell>
      <section className="section">
        <div className="container">
          <div className="eyebrow">About {brand.name} &bull; Leadership &amp; Founding Legacy</div>
          <h1 style={{ fontSize: '2.1rem' }}>Build an Operating System Customers Trust Because Every Outcome Is Verified</h1>
          <p style={{ maxWidth: 800, fontSize: 15.5 }}>
            {brand.name} — {brand.category} — connects real business operations to approved interventions and audited outcomes.
          </p>

          <div className="grid-2" style={{ marginTop: 22 }}>
            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 10 }}>
                <div className="brand-mark">AG</div>
                <div>
                  <h3 style={{ margin: 0 }}>Ashwin G</h3>
                  <div style={{ fontSize: 13, color: 'var(--indigo)', fontWeight: 600 }}>Founder, Chairman and CEO</div>
                </div>
              </div>
              <p style={{ fontSize: 13.5 }}>
                Leads {brand.name}&apos;s overall company vision, customer discovery, industry relationships, problem selection, commercial pricing standards, pilot outcomes, and strategic partnerships.
              </p>
            </div>

            <div className="card">
              <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 10 }}>
                <div className="brand-mark">KV</div>
                <div>
                  <h3 style={{ margin: 0 }}>Karthick V</h3>
                  <div style={{ fontSize: 13, color: 'var(--indigo)', fontWeight: 600 }}>Co-Founder, Executive Director and Managerial HR</div>
                </div>
              </div>
              <p style={{ fontSize: 13.5 }}>
                Directs executive operations, organizational governance, managerial human resources, cross-functional execution, and customer delivery accountability.
              </p>
            </div>
          </div>

          <div className="card" style={{ marginTop: 24, maxWidth: 680 }}>
            <div className="eyebrow">Request a Design Partner Pilot</div>
            <h3>Start Your 14-Day Risk-Free Pilot Diagnostic</h3>
            <form onSubmit={submitPilot} style={{ display: 'grid', gap: 12, marginTop: 12 }}>
              <input className="input" placeholder="Your Name" value={name} onChange={(e) => setName(e.target.value)} required />
              <input className="input" placeholder="Company / Business Name" value={company} onChange={(e) => setCompany(e.target.value)} required />
              <select className="select" value={role} onChange={(e) => setRole(e.target.value)}>
                <option>Owner / Managing Director</option>
                <option>Sales / Showroom / Agency Lead</option>
                <option>Operations Head / Plant Manager</option>
                <option>Clinic / Institute Administrator</option>
              </select>
              <select className="select" value={pkg} onChange={(e) => setPkg(e.target.value)}>
                <option>14-Day Live Pilot Trial (₹999 / $19)</option>
                <option>Tier 1 — Basic Starter (₹2,500 / $49)</option>
                <option>Tier 2 — Growth (₹3,500 / $79)</option>
                <option>Tier 3 — Scale Pro (₹6,500 / $149)</option>
                <option>Tier 4 — Ultra Pro (₹19,500 / $349)</option>
              </select>
              <textarea
                className="textarea"
                rows={3}
                placeholder="Describe your sector and bottleneck..."
                value={note}
                onChange={(e) => setNote(e.target.value)}
                required
              />
              <button type="submit" className="btn btn-primary">Submit Pilot Request</button>
            </form>
            {status && <div className="evidence-box" style={{ marginTop: 12 }}>{status}</div>}
          </div>

          <div id="privacy" className="card" style={{ marginTop: 28, maxWidth: 800 }}>
            <div className="eyebrow">Privacy &amp; Data Sovereignty</div>
            <h3 style={{ marginBottom: 8 }}>Built-In DPDP, TRAI DND &amp; GDPR Protection</h3>
            <p style={{ fontSize: 13.5, margin: 0 }}>
              Aegis Shield enforces strict tenant isolation, role-based contact masking for sales reps, instant opt-out suppression across every channel, and 100% customer ownership of all pipeline records and exported invoices.
            </p>
          </div>
        </div>
      </section>
    </SunlitShell>
  );
}
