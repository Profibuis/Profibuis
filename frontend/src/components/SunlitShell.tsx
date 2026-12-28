'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { ArrowRight, Menu, ShieldCheck, X } from 'lucide-react';
import { BrandLogo, useBrand } from '@/components/BrandMark';

export interface SunlitShellProps {
  children: React.ReactNode;
  currency?: string;
  onCurrencyChange?: (curr: string) => void;
}

export function SunlitShell({ children, currency = 'INR', onCurrencyChange }: SunlitShellProps) {
  const pathname = usePathname();
  const brand = useBrand();
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const navItems = [
    { href: '/#platform', label: 'Platform' },
    { href: '/#agents', label: 'AI Agents' },
    { href: '/#why', label: `Why ${brand.name}` },
    { href: '/#pricing', label: 'Pricing' },
    { href: '/about', label: 'Founders' },
  ];

  return (
    <div
      className="shell-design-bg"
      style={{
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      {/* Clean 68px Sticky Navbar */}
      <header className="site-header">
        <div className="container nav-inner">
          <Link href="/" className="brand" aria-label={`${brand.name} Home`}>
            <BrandLogo size={32} />
          </Link>

          <nav className={`nav-links ${mobileNavOpen ? 'nav-open' : ''}`} aria-label="Primary Navigation">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setMobileNavOpen(false)}
                className={`nav-link ${pathname === item.href ? 'active' : ''}`}
              >
                {item.label}
              </Link>
            ))}
          </nav>

          <div className="nav-actions">
            <select
              aria-label="Currency"
              className="select nav-currency-select"
              style={{
                width: 'auto',
                padding: '5px 9px',
                fontSize: 12,
                fontWeight: 600,
                borderRadius: 999,
                cursor: 'pointer',
                whiteSpace: 'nowrap',
                flexShrink: 0,
              }}
              value={currency}
              onChange={(e) => onCurrencyChange?.(e.target.value)}
            >
              <option value="INR">INR ₹</option>
              <option value="USD">USD $</option>
              <option value="EUR">EUR €</option>
              <option value="GBP">GBP £</option>
              <option value="AED">AED</option>
            </select>

            <Link href="/dashboard" className="btn btn-primary btn-sm nav-workspace-btn">
              <span className="workspace-open-word">Open </span>Workspace <ArrowRight size={13} className="nav-workspace-arrow" />
            </Link>

            <button
              type="button"
              className="btn btn-secondary btn-sm mobile-menu-btn"
              onClick={() => setMobileNavOpen((v) => !v)}
              aria-label="Toggle Menu"
            >
              {mobileNavOpen ? <X size={15} /> : <Menu size={15} />}
            </button>
          </div>
        </div>
      </header>

      <main style={{ flex: 1 }}>{children}</main>

      {/* Enterprise 4-Column Executive Footer */}
      <footer className="site-footer" style={{ paddingTop: 56, paddingBottom: 32 }}>
        <div className="container">
          <div className="footer-grid" style={{ marginBottom: 36 }}>
            <div>
              <div style={{ marginBottom: 12 }}>
                <BrandLogo size={30} />
              </div>
              <p style={{ margin: '0 0 14px', fontSize: 13.5, lineHeight: 1.65, color: 'var(--ink-secondary)', maxWidth: 320 }}>
                {brand.tagline}
              </p>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                <span className="pill pill-emerald" style={{ fontSize: 11 }}>DPDP 2023</span>
                <span className="pill pill-indigo" style={{ fontSize: 11 }}>GDPR Ready</span>
                <span className="pill pill-sky" style={{ fontSize: 11 }}>TRAI DND</span>
              </div>
            </div>

            <div>
              <div style={{ fontWeight: 700, fontSize: 13, color: 'var(--ink-primary)', marginBottom: 12, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                Operating Suite
              </div>
              <div style={{ display: 'grid', gap: 9, fontSize: 13.5 }}>
                <Link href="/#platform" style={{ color: 'var(--ink-secondary)' }}>12 Autonomous Engines</Link>
                <Link href="/onboarding" style={{ color: 'var(--ink-secondary)' }}>60s Sector Architect</Link>
                <Link href="/dashboard" style={{ color: 'var(--ink-secondary)' }}>16-Module Workspace</Link>
                <Link href="/sandbox" style={{ color: 'var(--ink-secondary)' }}>Quality Lab &amp; Sandbox</Link>
              </div>
            </div>

            <div>
              <div style={{ fontWeight: 700, fontSize: 13, color: 'var(--ink-primary)', marginBottom: 12, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                Solutions &amp; Pricing
              </div>
              <div style={{ display: 'grid', gap: 9, fontSize: 13.5 }}>
                <Link href="/#niches" style={{ color: 'var(--ink-secondary)' }}>Dealerships &amp; Mobility</Link>
                <Link href="/#niches" style={{ color: 'var(--ink-secondary)' }}>Multi-Specialty Clinics</Link>
                <Link href="/#niches" style={{ color: 'var(--ink-secondary)' }}>Real Estate &amp; Solar EPC</Link>
                <Link href="/#pricing" style={{ color: 'var(--ink-secondary)' }}>Global Flat Pricing</Link>
              </div>
            </div>

            <div>
              <div style={{ fontWeight: 700, fontSize: 13, color: 'var(--ink-primary)', marginBottom: 12, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                Governance &amp; Trust
              </div>
              <div style={{ display: 'grid', gap: 9, fontSize: 13.5 }}>
                <Link href="/terms" style={{ color: 'var(--ink-secondary)' }}>Terms of Service</Link>
                <Link href="/privacy" style={{ color: 'var(--ink-secondary)' }}>Privacy Policy</Link>
                <Link href="/refunds" style={{ color: 'var(--ink-secondary)' }}>Refund &amp; Cancellation</Link>
                <Link href="/status" style={{ color: 'var(--ink-secondary)' }}>System Status</Link>
                <Link href="/about" style={{ color: 'var(--ink-secondary)' }}>Founders &amp; Leadership</Link>
                <Link href="/platform#security" style={{ color: 'var(--ink-secondary)' }}>Profibuis Aegis™ Shield</Link>
                <Link href="/#faq" style={{ color: 'var(--ink-secondary)' }}>Executive FAQ</Link>
              </div>
            </div>
          </div>

          <div
            style={{
              borderTop: '1px solid var(--border-hairline)',
              paddingTop: 18,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: 12,
              fontSize: 12.5,
              color: 'var(--ink-muted)',
            }}
          >
            <span>
              <ShieldCheck size={14} color="var(--emerald)" style={{ verticalAlign: 'middle', marginRight: 6 }} />
              {brand.name} &bull; {brand.category} &bull; {brand.invoicePrefix} Verified Billing
            </span>
            <span>
              Ashwin G (Founder, Chairman &amp; CEO) &bull; Karthick V (Co-Founder, Executive Director &amp; Managerial HR)
            </span>
          </div>
        </div>
      </footer>
    </div>
  );
}
