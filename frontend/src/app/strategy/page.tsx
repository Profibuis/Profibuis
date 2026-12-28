'use client';

import React from 'react';
import { SunlitShell } from '@/components/SunlitShell';
import { useBrand } from '@/components/BrandMark';

export default function StrategyPage() {
  const brand = useBrand();
  return (
    <SunlitShell>
      <section className="section">
        <div className="container">
          <div className="eyebrow">Commercial &amp; Execution Plan</div>
          <h1 style={{ fontSize: '2.1rem' }}>Win Through Proof, Not Hype — 90-Day Evidence-Gated Roadmap</h1>
          <p style={{ maxWidth: 780, fontSize: 15.5 }}>
            {brand.name} operates with zero upfront infrastructure burden and 100% transparent global fixed-price tiers.
          </p>

          <div className="grid-3" style={{ marginTop: 22 }}>
            <div className="card">
              <div className="eyebrow">Phase 1 &bull; Days 1–30</div>
              <h3>Focused Discovery &amp; Pilot Trial</h3>
              <ul style={{ paddingLeft: 18, fontSize: 13.5, color: 'var(--ink-secondary)' }}>
                <li>60-second Profibuis Morph™ onboarding for your exact sector</li>
                <li>2-Minute Profibuis Bridge™ CSV Migration &amp; Funnel Audit</li>
                <li>Risk-free 14-day Live Pilot Trial (₹999 / $19 credited 100%)</li>
              </ul>
            </div>
            <div className="card">
              <div className="eyebrow">Phase 2 &bull; Days 31–60</div>
              <h3>Autonomous Concierge &amp; Proof</h3>
              <ul style={{ paddingLeft: 18, fontSize: 13.5, color: 'var(--ink-secondary)' }}>
                <li>Sub-2s 24/7 multilingual WhatsApp &amp; email qualification</li>
                <li>Profibuis Studio™ QR Flyers &amp; Instant Booking Links</li>
                <li>Profibuis Scout™ 3-Touch Dignified B2B Outreach</li>
              </ul>
            </div>
            <div className="card">
              <div className="eyebrow">Phase 3 &bull; Days 61–90</div>
              <h3>Enterprise Scale &amp; Boardroom BI</h3>
              <ul style={{ paddingLeft: 18, fontSize: 13.5, color: 'var(--ink-secondary)' }}>
                <li>All 12 Iconic Profibuis Engines working in concert</li>
                <li>Profibuis Analyst™ BI + Profibuis Sandbox™ Workflows</li>
                <li>Tally / QuickBooks / Xero GST/VAT accounting sync</li>
              </ul>
            </div>
          </div>
        </div>
      </section>
    </SunlitShell>
  );
}
