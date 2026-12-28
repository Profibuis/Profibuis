'use client';

import React from 'react';
import Link from 'next/link';
import { SunlitShell } from '@/components/SunlitShell';
import { useBrand } from '@/components/BrandMark';

export default function PrivacyPage() {
  const brand = useBrand();

  return (
    <SunlitShell>
      <section className="section">
        <div className="container" style={{ maxWidth: 860 }}>
          <div className="eyebrow">Legal &bull; Privacy Policy</div>
          <h1 style={{ fontSize: '2.1rem', marginBottom: 8 }}>Privacy Policy</h1>
          <p style={{ color: 'var(--ink-muted)', fontSize: 13.5, marginBottom: 24 }}>
            Last updated: December 28, 2026 &bull; Applies to {brand.name} ({brand.category})
          </p>

          <div className="card" style={{ display: 'grid', gap: 18, lineHeight: 1.7, fontSize: 14.5 }}>
            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>1. Information We Collect</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                We collect information you provide directly, including account details (name, email, company, role),
                workspace CRM data (leads, contacts, notes, tasks, pipeline records), and support or pilot requests.
                We also collect basic technical metadata needed to operate and secure the Service.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>2. How We Use Your Data</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                We use collected information to authenticate users, isolate workspace data, run configured CRM workflows,
                generate invoices and reports, prevent abuse, and respond to customer support requests. We do not sell
                your customer CRM data.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>3. AI &amp; LLM Processing</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                When you invoke AI-assisted features (such as lead qualification, drafting, or assistant queries), the
                relevant prompt context may be processed by configured AI model providers strictly to generate your
                requested output. Workspaces can also run without external AI keys using the built-in deterministic
                workflow engine.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>4. Payments &amp; Third-Party Services</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                Subscription payments are processed by third-party payment providers (such as Dodo Payments, Razorpay,
                or Stripe, depending on region). We do not store full payment card numbers on {brand.name} servers.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>5. Security &amp; Retention</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                We apply authentication, workspace-level data isolation, encrypted transport (HTTPS), rate limiting,
                and opt-out suppression controls aligned with India&apos;s DPDP Act 2023, TRAI DND guidelines, and GDPR
                principles. Data is retained while your account is active or as required by applicable tax and legal
                obligations.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>6. Your Rights &amp; Data Deletion</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                You may request access to, correction of, export of, or deletion of your account and workspace data at
                any time by emailing{' '}
                <a href={`mailto:${brand.supportEmail}`} style={{ color: 'var(--indigo)' }}>
                  {brand.supportEmail}
                </a>
                . For billing and cancellation details, see our{' '}
                <Link href="/refunds" style={{ color: 'var(--indigo)' }}>
                  Refund &amp; Cancellation Policy
                </Link>
                .
              </p>
            </div>
          </div>
        </div>
      </section>
    </SunlitShell>
  );
}
