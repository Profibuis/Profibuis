'use client';

import React from 'react';
import { SunlitShell } from '@/components/SunlitShell';
import { SectorOnboardingBot } from '@/components/SectorOnboardingBot';
import { useBrand } from '@/components/BrandMark';

export default function OnboardingPage() {
  const brand = useBrand();
  return (
    <SunlitShell>
      <section className="section">
        <div className="container" style={{ maxWidth: 1020 }}>
          <div style={{ marginBottom: 24 }}>
            <div className="eyebrow">{brand.name} &bull; Autonomous Sector Architect</div>
            <h1 style={{ fontSize: 'clamp(1.8rem, 3vw, 2.5rem)', marginBottom: 8 }}>
              Configure {brand.name} Around Your Exact Business in Under 60 Seconds
            </h1>
            <p style={{ fontSize: 15.5, maxWidth: 740 }}>
              Complete this 3-step Autonomous Sector Architect flow to map your pipeline stages, custom fields, multilingual playbooks, and Sales Concierge before entering your workspace.
            </p>
          </div>
          <SectorOnboardingBot mode="fullscreen" />
        </div>
      </section>
    </SunlitShell>
  );
}
