'use client';

import React from 'react';
import { SunlitShell } from '@/components/SunlitShell';
import { AgentConstellation } from '@/components/AgentConstellation';
import { LiveAgentChoreography } from '@/components/LiveAgentChoreography';
import { useBrand } from '@/components/BrandMark';

export default function IconicEnginesPage() {
  const brand = useBrand();
  return (
    <SunlitShell>
      <section className="section">
        <div className="container" style={{ display: 'grid', gap: 28 }}>
          <div>
            <div className="eyebrow">{brand.name} Product Suite</div>
            <h1 style={{ fontSize: '2.1rem' }}>12 Iconic Autonomous Engines</h1>
            <p style={{ maxWidth: 760, fontSize: 15.5 }}>
              Every engine in {brand.name} coordinates inside one unified Autonomous Business Operating System—from 60-second sector onboarding and website gap analysis to sub-2s lead qualification, read-only SQL analytics, and {brand.invoicePrefix} invoicing.
            </p>
          </div>
          <LiveAgentChoreography />
          <AgentConstellation />
        </div>
      </section>
    </SunlitShell>
  );
}
