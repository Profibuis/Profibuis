'use client';

import React from 'react';
import Link from 'next/link';
import { SunlitShell } from '@/components/SunlitShell';
import { useBrand } from '@/components/BrandMark';

export default function TermsPage() {
  const brand = useBrand();

  return (
    <SunlitShell>
      <section className="section">
        <div className="container" style={{ maxWidth: 860 }}>
          <div className="eyebrow">Legal &bull; Terms of Service</div>
          <h1 style={{ fontSize: '2.1rem', marginBottom: 8 }}>Terms of Service</h1>
          <p style={{ color: 'var(--ink-muted)', fontSize: 13.5, marginBottom: 24 }}>
            Last updated: December 28, 2026 &bull; Applies to {brand.name} ({brand.category})
          </p>

          <div className="card" style={{ display: 'grid', gap: 18, lineHeight: 1.7, fontSize: 14.5 }}>
            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>1. Acceptance of Terms</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                By accessing or using {brand.name} (&ldquo;the Service&rdquo;), you agree to be bound by these Terms of
                Service. If you are using the Service on behalf of a business or organization, you represent that you
                have authority to bind that entity.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>2. Service Description</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                {brand.name} provides a flat-tier AI CRM and workspace operating platform including 16 modules and
                12 AI workflow agents. Features are provided as described on the platform, and human approval is
                required before invoices are sent.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>3. Accounts &amp; Security</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                You are responsible for maintaining the confidentiality of your account credentials and for all activity
                under your workspace. Notify us promptly at{' '}
                <a href={`mailto:${brand.supportEmail}`} style={{ color: 'var(--indigo)' }}>
                  {brand.supportEmail}
                </a>{' '}
                if you suspect unauthorized access.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>4. Acceptable Use &amp; AI Agents</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                You agree not to use {brand.name} or its AI agents for unlawful outreach, spam, fraud, harassment,
                infringing content, or attempts to bypass platform security controls. Outbound messaging must comply
                with applicable consent and anti-spam laws, including India&apos;s DPDP Act 2023, TRAI DND rules, GDPR,
                and CAN-SPAM where applicable.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>5. Subscriptions, Billing &amp; Cancellation</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                Paid plans are billed at the fixed workspace prices shown on our{' '}
                <Link href="/#pricing" style={{ color: 'var(--indigo)' }}>
                  Pricing section
                </Link>
                . You may cancel your subscription at any time. Refund eligibility is governed by our{' '}
                <Link href="/refunds" style={{ color: 'var(--indigo)' }}>
                  Refund &amp; Cancellation Policy
                </Link>
                . Applicable taxes (such as GST/VAT) are calculated at checkout.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>6. Customer Data &amp; Privacy</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                You retain ownership of all customer and business data you upload to your workspace. We process data
                solely to provide and support the Service as described in our{' '}
                <Link href="/privacy" style={{ color: 'var(--indigo)' }}>
                  Privacy Policy
                </Link>
                .
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>7. Limitation of Liability</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                AI-generated drafts, scores, and recommendations are provided to assist your team and should be
                reviewed before external commercial commitments. To the maximum extent permitted by law, {brand.name}{' '}
                is not liable for indirect, incidental, or consequential damages arising from use of the Service.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>8. Governing Law &amp; Contact</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                These Terms are governed by the laws of India. For questions regarding these Terms, contact us at{' '}
                <a href={`mailto:${brand.supportEmail}`} style={{ color: 'var(--indigo)' }}>
                  {brand.supportEmail}
                </a>
                .
              </p>
            </div>
          </div>
        </div>
      </section>
    </SunlitShell>
  );
}
