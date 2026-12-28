'use client';

import React from 'react';
import Link from 'next/link';
import { SunlitShell } from '@/components/SunlitShell';
import { useBrand } from '@/components/BrandMark';

export default function RefundsPage() {
  const brand = useBrand();

  return (
    <SunlitShell>
      <section className="section">
        <div className="container" style={{ maxWidth: 860 }}>
          <div className="eyebrow">Legal &bull; Refund &amp; Cancellation Policy</div>
          <h1 style={{ fontSize: '2.1rem', marginBottom: 8 }}>Refund &amp; Cancellation Policy</h1>
          <p style={{ color: 'var(--ink-muted)', fontSize: 13.5, marginBottom: 24 }}>
            Last updated: December 28, 2026 &bull; Applies to {brand.name} ({brand.category})
          </p>

          <div className="card" style={{ display: 'grid', gap: 18, lineHeight: 1.7, fontSize: 14.5 }}>
            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>1. Cancel Anytime</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                You can cancel your {brand.name} subscription at any time before your next renewal date. After
                cancellation, your workspace remains active through the end of the current paid billing period, and no
                future renewal charges will be made.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>2. 14-Day Refund Window</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                If you are not satisfied with your initial subscription or pilot payment, you may request a full refund
                within <strong>14 calendar days</strong> of the charge date. Refund requests made after 14 days from
                billing are generally not eligible for a partial or prorated refund, except where required by applicable
                law.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>3. Duplicate or Billing Errors</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                If you believe you were charged in error or billed twice for the same billing cycle, contact us
                immediately and we will investigate and issue a refund for verified billing errors.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>4. How to Request a Cancellation or Refund</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                Email{' '}
                <a href={`mailto:${brand.supportEmail}`} style={{ color: 'var(--indigo)' }}>
                  {brand.supportEmail}
                </a>{' '}
                from your registered account email with your workspace name and invoice reference ({brand.invoicePrefix}
                …). Approved refunds are processed back to the original payment method through our payment provider;
                settlement time depends on your bank or card issuer.
              </p>
            </div>

            <div>
              <h2 style={{ fontSize: '1.15rem', marginBottom: 6 }}>5. Related Policies</h2>
              <p style={{ margin: 0, color: 'var(--ink-secondary)' }}>
                Please also review our{' '}
                <Link href="/terms" style={{ color: 'var(--indigo)' }}>
                  Terms of Service
                </Link>
                ,{' '}
                <Link href="/privacy" style={{ color: 'var(--indigo)' }}>
                  Privacy Policy
                </Link>
                , and{' '}
                <Link href="/#pricing" style={{ color: 'var(--indigo)' }}>
                  Pricing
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
