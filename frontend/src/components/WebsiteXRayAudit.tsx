'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Globe,
  Rocket,
  Search,
  Send,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import { apiFetch } from '@/lib/api';

export interface WebsiteXRayAuditProps {
  onProvisioned?: () => void;
}

export function WebsiteXRayAudit({ onProvisioned }: WebsiteXRayAuditProps) {
  const router = useRouter();
  const [urlInput, setUrlInput] = useState('https://example.com');
  const [loading, setLoading] = useState(false);
  const [scanData, setScanData] = useState<any>(null);
  const [errorMsg, setErrorMsg] = useState('');
  const [actionBanner, setActionBanner] = useState('');

  async function runScan(customUrl?: string) {
    const target = (customUrl ?? urlInput).trim();
    if (!target) return;
    setLoading(true);
    setErrorMsg('');
    setActionBanner('');
    try {
      const res = await apiFetch('/api/v1/enterprise/xray-audit/analyze', {
        method: 'POST',
        body: JSON.stringify({ url: target }),
      });
      setScanData(res);
    } catch (err: any) {
      setErrorMsg(err.message || 'Could not audit website.');
    } finally {
      setLoading(false);
    }
  }

  async function launchPrefilledWorkspace() {
    if (!scanData) return;
    setActionBanner('Provisioning your pre-filled workspace...');
    try {
      await apiFetch('/api/v1/enterprise/xray-audit/provision', {
        method: 'POST',
        body: JSON.stringify({
          blueprint: scanData.blueprint,
          diagnosis: scanData.diagnosis,
        }),
      });
      setActionBanner(`Provisioned workspace for ${scanData.extracted.company_name}!`);
      onProvisioned?.();
      router.push('/dashboard');
    } catch (err: any) {
      setErrorMsg(err.message || 'Provisioning failed.');
    }
  }

  async function sendDignifiedReport() {
    if (!scanData) return;
    const topGap = scanData.diagnosis?.gaps?.[0]?.gap_type || 'Lead response friction';
    try {
      const res = await apiFetch('/api/v1/enterprise/xray-audit/dignified-report', {
        method: 'POST',
        body: JSON.stringify({
          company_name: scanData.extracted.company_name,
          domain: scanData.extracted.domain,
          icp_score: scanData.diagnosis.icp_fit_score,
          verified_observation: `${topGap} observed on ${scanData.extracted.domain}`,
        }),
      });
      setActionBanner(
        `Dignified Touch 1 queued (${res.dignity_touch?.stage || 'sent'}; 3-touch cap & 90-day cool-down active).`
      );
    } catch (err: any) {
      setErrorMsg(err.message || 'Report request blocked.');
    }
  }

  return (
    <div className="card" style={{ padding: 28, borderColor: 'var(--border-strong)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: 12, marginBottom: 18 }}>
        <div>
          <div className="eyebrow">
            <Sparkles size={14} /> Profibuis Scout™ &bull; Command™ &bull; Morph™
          </div>
          <h2 style={{ fontSize: '1.75rem', margin: 0 }}>Instant Website Operations Scanner &amp; Gap Filler</h2>
          <p style={{ margin: '6px 0 0', fontSize: 14 }}>
            Paste any business website URL. Profibuis respectfully scans public pages, diagnoses revenue leakage gaps, and prepares a pre-filled workspace automatically.
          </p>
        </div>
        <span className="pill pill-emerald">
          <ShieldCheck size={13} /> Profibuis Aegis™ Privacy-Safe Scan
        </span>
      </div>

      {/* URL Input Bar */}
      <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 14 }}>
        <div style={{ position: 'relative', flex: '1 1 320px', display: 'flex', alignItems: 'center' }}>
          <Globe size={15} color="var(--ink-muted)" style={{ position: 'absolute', left: 12 }} />
          <input
            aria-label="Enter business website URL for operational audit"
            className="input mono"
            style={{ paddingLeft: 36 }}
            placeholder="https://example.com"
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') runScan();
            }}
          />
        </div>
        <button type="button" className="btn btn-primary" onClick={() => runScan()} disabled={loading}>
          <Search size={15} /> {loading ? 'Scanning Funnel...' : 'Scan Website Funnel'}
        </button>
      </div>

      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 18 }}>
        {['https://example.com', 'https://wikipedia.org'].map((sample) => (
          <button
            key={sample}
            type="button"
            className="btn btn-secondary btn-sm mono"
            onClick={() => {
              setUrlInput(sample);
              runScan(sample);
            }}
          >
            Try {sample}
          </button>
        ))}
      </div>

      {errorMsg && (
        <div className="pill pill-rose" style={{ marginBottom: 14 }}>
          <AlertTriangle size={13} /> {errorMsg}
        </div>
      )}
      {actionBanner && (
        <div className="pill pill-emerald" style={{ marginBottom: 14 }}>
          <CheckCircle2 size={13} /> {actionBanner}
        </div>
      )}

      {/* Diagnostic Scorecard Output */}
      {scanData && (
        <div style={{ display: 'grid', gap: 18 }}>
          <div className="grid-3">
            <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div className="eyebrow">A. Business Profile &amp; Channels</div>
              <h3 style={{ fontSize: 16, marginBottom: 4 }}>{scanData.extracted.company_name}</h3>
              <div className="mono" style={{ fontSize: 12, color: 'var(--indigo)', marginBottom: 8 }}>
                {scanData.extracted.domain} &bull; {scanData.extracted.crawled_paths.length} page(s) scanned
              </div>
              <div style={{ fontSize: 12.5, color: 'var(--ink-secondary)', marginBottom: 8 }}>
                <strong>Audience:</strong> {scanData.extracted.target_audience}
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                {(scanData.extracted.lead_capture_channels || []).map((ch: string) => (
                  <span key={ch} className="pill pill-sky">{ch}</span>
                ))}
              </div>
            </div>

            <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div className="eyebrow">Offerings &amp; Discoverability</div>
              <ul style={{ margin: '0 0 8px', paddingLeft: 16, fontSize: 12.5, color: 'var(--ink-primary)' }}>
                {(scanData.extracted.offerings || []).slice(0, 4).map((o: string) => (
                  <li key={o}>{o}</li>
                ))}
              </ul>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                {(scanData.extracted.missing_seo_schema || []).slice(0, 2).map((s: string) => (
                  <span key={s} className="pill pill-amber">{s}</span>
                ))}
              </div>
            </div>

            <div className="card card-sm" style={{ background: 'linear-gradient(135deg, var(--indigo-soft) 0%, var(--emerald-soft) 100%)', borderColor: 'var(--border-strong)' }}>
              <div className="eyebrow">Profibuis Command™ Scorecard</div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <div>
                  <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Ops Health</div>
                  <div className="mono" style={{ fontSize: 22, fontWeight: 800, color: 'var(--amber)' }}>
                    {scanData.diagnosis.ops_health_score}/100
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Fit Score</div>
                  <div className="mono" style={{ fontSize: 22, fontWeight: 800, color: 'var(--emerald)' }}>
                    {scanData.diagnosis.icp_fit_score}/100
                  </div>
                </div>
              </div>
              <div style={{ fontSize: 12, color: 'var(--ink-secondary)' }}>
                Current Lag: <strong>{scanData.diagnosis.estimated_response_lag}</strong> &rarr; Profibuis:{' '}
                <strong style={{ color: 'var(--emerald)' }}>{scanData.diagnosis.valueos_target_lag}</strong>
              </div>
            </div>
          </div>

          <div>
            <div className="eyebrow">
              B. Top {Math.min(3, scanData.diagnosis.gaps_found_count)} of {scanData.diagnosis.gaps_found_count} Operational Gaps Diagnosed
            </div>
            <div className="grid-3">
              {(scanData.diagnosis.gaps || []).slice(0, 3).map((gap: any, idx: number) => (
                <div key={idx} className="card card-sm" style={{ borderLeft: `3px solid ${gap.severity === 'high' ? 'var(--rose)' : 'var(--amber)'}` }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', marginBottom: 6, gap: 6 }}>
                    <span className={`pill ${gap.severity === 'high' ? 'pill-rose' : 'pill-amber'}`}>
                      {gap.severity.toUpperCase()} IMPACT
                    </span>
                    <span className="pill pill-indigo">{gap.valueos_engine.split(' (')[0]}</span>
                  </div>
                  <strong style={{ fontSize: 13.5, display: 'block', marginBottom: 4 }}>{gap.gap_type}</strong>
                  <p style={{ fontSize: 12, margin: '0 0 6px' }}>{gap.business_impact}</p>
                  <div style={{ fontSize: 12, color: 'var(--emerald)', fontWeight: 600 }}>
                    Fix: {gap.exact_fix}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card card-sm" style={{ background: 'var(--bg-subtle)', borderColor: 'var(--border-strong)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 12 }}>
              <div>
                <div className="eyebrow" style={{ marginBottom: 2 }}>C. Auto-Provisioned Profibuis Morph™ Blueprint</div>
                <strong style={{ fontSize: 15 }}>
                  {scanData.blueprint.sector_label} &bull; Concierge: {scanData.blueprint.client_bot?.bot_name}
                </strong>
              </div>
              <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                <button type="button" className="btn btn-primary btn-sm" onClick={launchPrefilledWorkspace}>
                  <Rocket size={14} /> Launch Pre-Filled Workspace <ArrowRight size={13} />
                </button>
                <button type="button" className="btn btn-secondary btn-sm" onClick={sendDignifiedReport}>
                  <Send size={14} /> Send Dignified Gap Report
                </button>
              </div>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
              {(scanData.blueprint.stages || []).map((st: string, i: number) => (
                <span key={st} className="pill pill-indigo">{i + 1}. {st}</span>
              ))}
            </div>
            <div className="evidence-box" style={{ fontSize: 12 }}>
              <strong>Brand-Safe Touch-1 Preview:</strong> {scanData.dignified_outreach_preview}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
