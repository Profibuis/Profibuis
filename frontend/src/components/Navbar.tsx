'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, Menu, Moon, Sun, X } from 'lucide-react';

export function Navbar() {
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const current = document.documentElement.getAttribute('data-theme');
    if (current === 'light' || current === 'dark') {
      setTheme(current);
    }
    const onScroll = () => setScrolled(window.scrollY > 18);
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const toggleTheme = () => {
    const next = theme === 'dark' ? 'light' : 'dark';
    setTheme(next);
    document.documentElement.setAttribute('data-theme', next);
    try {
      window.localStorage.setItem('profibuis_theme', next);
    } catch {
      // ignore storage errors
    }
  };

  const navLinks = [
    { label: 'Home', href: '/' },
    { label: 'Features', href: '/#features' },
    { label: 'Modules', href: '/#modules' },
    { label: 'Pricing', href: '/#pricing' },
    { label: 'FAQ', href: '/#faq' },
    { label: 'Sandbox', href: '/sandbox/' },
  ];

  return (
    <header className={`glass-nav-wrap ${scrolled ? 'is-scrolled' : ''}`}>
      <div className="container">
        <nav className="glass-nav" aria-label="Primary Navigation">
          <Link href="/" className="nav-brand">
            <span className="nav-brand-badge">P.</span>
            <span className="nav-brand-name">Profibuis</span>
          </Link>

          <div className="nav-links-desktop">
            {navLinks.map((item) => (
              <Link key={item.label} href={item.href} className="nav-link-item">
                {item.label}
              </Link>
            ))}
          </div>

          <div className="nav-actions">
            <button
              type="button"
              onClick={toggleTheme}
              className="theme-toggle-btn"
              aria-label={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
              title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
            >
              {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
            </button>

            <Link href="/dashboard/" className="nav-signin-link">
              Sign in
            </Link>

            <Link href="/#demo-form" className="btn-grad btn-sm">
              <span>Get Started Free</span>
              <ArrowRight size={14} />
            </Link>

            <button
              type="button"
              className="nav-mobile-toggle"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label={mobileOpen ? 'Close menu' : 'Open menu'}
              aria-expanded={mobileOpen}
            >
              {mobileOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </nav>

        {mobileOpen && (
          <div className="nav-mobile-drawer">
            {navLinks.map((item) => (
              <Link
                key={item.label}
                href={item.href}
                className="nav-mobile-link"
                onClick={() => setMobileOpen(false)}
              >
                {item.label}
              </Link>
            ))}
            <div className="nav-mobile-cta">
              <Link
                href="/dashboard/"
                className="btn-glass btn-full"
                onClick={() => setMobileOpen(false)}
              >
                Sign in
              </Link>
              <Link
                href="/#demo-form"
                className="btn-grad btn-full"
                onClick={() => setMobileOpen(false)}
              >
                <span>Get Started Free</span>
                <ArrowRight size={15} />
              </Link>
            </div>
          </div>
        )}
      </div>
    </header>
  );
}
