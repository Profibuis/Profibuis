'use client';

import React, { FormEvent, useEffect, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { ArrowLeft, ArrowRight, Eye, EyeOff, LockKeyhole, ShieldCheck } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import styles from './page.module.css';

export default function SignInPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [checking, setChecking] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    apiFetch('/api/v1/auth/me')
      .then(() => { if (active) router.replace('/dashboard/'); })
      .catch(() => { if (active) setChecking(false); });
    return () => { active = false; };
  }, [router]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setBusy(true);
    try {
      await apiFetch('/api/v1/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: email.trim().toLowerCase(), password }),
      });
      router.replace('/dashboard/');
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Sign-in failed. Check your details and try again.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className={styles.page}>
      <div className={styles.ambient} aria-hidden="true" />
      <header className={styles.topbar}>
        <Link href="/" className={styles.brand}><span className={styles.mark}>P.</span><span>Profibuis</span></Link>
        <Link href="/" className={styles.back}><ArrowLeft size={15} /> Back to website</Link>
      </header>
      <section className={styles.layout}>
        <div className={styles.story}>
          <span className={styles.eyebrow}><span /> YOUR CUSTOMER WORK, IN ONE PLACE</span>
          <h1>A calmer way to manage every customer relationship.</h1>
          <p>See your pipeline, coordinate follow-ups, review important actions and keep your team aligned from one workspace.</p>
          <div className={styles.points}>
            <div><ShieldCheck size={18} /><span>Workspace-level access controls</span></div>
            <div><LockKeyhole size={18} /><span>Private, authenticated workspace</span></div>
            <div><ArrowRight size={18} /><span>Human approval for important actions</span></div>
          </div>
        </div>
        <div className={styles.card}>
          <div className={styles.cardTop}><span className={styles.cardIcon}><LockKeyhole size={19} /></span><span className={styles.secure}>SECURE SIGN IN</span></div>
          <h2>Welcome back</h2>
          <p className={styles.sub}>Sign in with your Profibuis workspace account.</p>
          {error && <div className={styles.error} role="alert">{error}</div>}
          <form onSubmit={submit} className={styles.form}>
            <label htmlFor="email">Work email</label>
            <input id="email" type="email" autoComplete="username" required maxLength={160}
              value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@company.com" />
            <div className={styles.passwordLabel}><label htmlFor="password">Password</label><span>Use your workspace password</span></div>
            <div className={styles.passwordWrap}>
              <input id="password" type={showPassword ? 'text' : 'password'} autoComplete="current-password"
                required maxLength={160} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Enter your password" />
              <button type="button" onClick={() => setShowPassword((v) => !v)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
                {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
              </button>
            </div>
            <button className={styles.submit} type="submit" disabled={busy || checking}>
              {busy ? 'Signing in…' : checking ? 'Checking session…' : 'Sign in to Profibuis'} <ArrowRight size={17} />
            </button>
          </form>
          <div className={styles.cardFoot}>Need an account? Ask your workspace administrator to invite you.</div>
        </div>
      </section>
      <footer className={styles.footer}><span>Profibuis</span><span>Private by design · People stay in control</span><Link href="/privacy">Privacy</Link></footer>
    </main>
  );
}
