'use client';

import React, { useState } from 'react';
import {
  AlertOctagon,
  Building2,
  Calendar,
  Check,
  CheckCircle2,
  Database,
  Download,
  Globe,
  KeyRound,
  Lock,
  Plug,
  Plus,
  QrCode,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Webhook,
} from 'lucide-react';
import { apiFetch, formatMoney, getApiBase } from '@/lib/api';
import { computeRoiSnapshot } from '@/lib/catalog';
import { setBrandConfigLocal } from '@/config/brand';
import { useBrand } from '@/components/BrandMark';

/* Module 2: AI Autopilot (Governed NL Objective Planner) */
export function AutopilotModule({
  objectives,
  onRefresh,
  onBanner,
}: {
  objectives: any[];
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  const [objectiveInput, setObjectiveInput] = useState(
    'Audit stalled quotes over 48 hours and prepare owner-approved WhatsApp check-ins'
  );
  const [submitting, setSubmitting] = useState(false);

  async function submitObjective(e: React.FormEvent) {
    e.preventDefault();
    if (!objectiveInput.trim()) return;
    setSubmitting(true);
    try {
      const res = await apiFetch('/api/v1/os/autopilot/objectives', {
        method: 'POST',
        body: JSON.stringify({ objective: objectiveInput }),
      });
      onBanner(`Objective queued cleanly (${res.execution_id}) — awaiting human approval.`);
      onRefresh();
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div style={{ display: 'grid', gap: 18 }}>
      <div className="card">
        <div className="eyebrow"><Sparkles size={13} /> Governed Autonomous Objective Planner</div>
        <p style={{ fontSize: 13.5, marginBottom: 14 }}>
          Enter an executive objective. The orchestration engine decomposes tasks with strict tool boundaries, retry budgets, and mandatory human approval before external actions.
        </p>
        <form onSubmit={submitObjective} style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <input
            aria-label="Business Objective"
            className="input"
            style={{ flex: '1 1 360px' }}
            value={objectiveInput}
            onChange={(e) => setObjectiveInput(e.target.value)}
            placeholder="e.g., Discover high-fit automotive fleet accounts in Chennai and prepare Touch 1 drafts..."
          />
          <button type="submit" className="btn btn-primary btn-sm" disabled={submitting}>
            {submitting ? 'Planning...' : 'Decompose Objective'}
          </button>
        </form>
      </div>

      <div style={{ display: 'grid', gap: 14 }}>
        {objectives.map((obj) => (
          <div key={obj.id} className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginBottom: 4 }}>
                  <span className="mono" style={{ fontSize: 11, color: 'var(--indigo)', fontWeight: 700 }}>{obj.execution_id}</span>
                  <span
                    className={`pill ${
                      obj.status === 'completed' ? 'pill-emerald' : obj.status === 'stopped' ? 'pill-rose' : 'pill-amber'
                    }`}
                  >
                    {obj.status.replace('_', ' ')}
                  </span>
                </div>
                <strong style={{ fontSize: 15.5 }}>{obj.objective}</strong>
              </div>

              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {obj.status === 'awaiting_approval' && (
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/os/autopilot/objectives/${obj.id}/approve`, { method: 'POST' });
                      onBanner(`Objective ${obj.execution_id} approved & executed.`);
                      onRefresh();
                    }}
                  >
                    <Check size={13} /> Approve &amp; Run
                  </button>
                )}
                {obj.status !== 'stopped' && obj.status !== 'completed' && (
                  <button
                    type="button"
                    className="btn btn-danger btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/os/autopilot/objectives/${obj.id}/stop`, { method: 'POST' });
                      onBanner(`EMERGENCY STOP activated on ${obj.execution_id}.`);
                      onRefresh();
                    }}
                  >
                    <AlertOctagon size={13} /> Emergency Stop
                  </button>
                )}
              </div>
            </div>

            <div className="grid-3" style={{ gap: 10, marginBottom: 12 }}>
              {(obj.plan || []).map((st: any) => (
                <div key={st.step} className="evidence-box" style={{ borderLeftColor: st.requires_approval ? 'var(--amber)' : 'var(--indigo)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11.5, marginBottom: 3 }}>
                    <strong>Step {st.step}: {st.engine}</strong>
                    <span className="mono">{st.status}</span>
                  </div>
                  <div style={{ fontSize: 12.5 }}>{st.title}</div>
                  <div className="mono" style={{ fontSize: 10.5, color: 'var(--ink-muted)', marginTop: 4 }}>{st.tool}</div>
                </div>
              ))}
            </div>

            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', fontSize: 11.5, color: 'var(--ink-muted)' }}>
              <span>Memory Scope: <strong className="mono">{obj.memory_scope}</strong></span>
              <span>&bull; Retries: <strong className="mono">{obj.retry_budget}</strong></span>
              <span>&bull; Timeout: <strong className="mono">{obj.timeout_seconds}s</strong></span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* Module 3: Lead Discovery */
export function LeadDiscoveryModule({
  prospects,
  activeSectorLabel,
  onRefresh,
  onBanner,
}: {
  prospects: any[];
  activeSectorLabel: string;
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  const [sectorQuery, setSectorQuery] = useState(activeSectorLabel || 'Automobile Dealership');
  const [city, setCity] = useState('Chennai');
  const [xrayUrl, setXrayUrl] = useState('https://southerngears.example.in');
  const [xrayResult, setXrayResult] = useState<any>(null);

  return (
    <div className="grid-2" style={{ alignItems: 'start' }}>
      <div className="card">
        <div className="eyebrow"><Globe size={13} /> 4-Stage Public Directory Discovery</div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 14 }}>
          <input className="input" style={{ flex: '1 1 160px' }} value={sectorQuery} onChange={(e) => setSectorQuery(e.target.value)} placeholder="Sector..." />
          <input className="input" style={{ flex: '0 1 120px' }} value={city} onChange={(e) => setCity(e.target.value)} placeholder="City" />
          <button
            type="button"
            className="btn btn-primary btn-sm"
            onClick={async () => {
              const res = await apiFetch('/api/v1/enterprise/growth/discover', {
                method: 'POST',
                body: JSON.stringify({ sector_query: sectorQuery, city }),
              });
              onBanner(`Growth Scout discovered ${res.qualified_prospects?.length || 0} high-fit accounts (ICP >= 85).`);
              onRefresh();
            }}
          >
            Run Discovery
          </button>
        </div>

        <div style={{ display: 'grid', gap: 10 }}>
          {prospects.map((p) => (
            <div key={p.id} className="evidence-box">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <strong>{p.company_name}</strong>
                <span className="pill pill-emerald mono">ICP {p.icp_score}/100</span>
              </div>
              <div style={{ fontSize: 12.5, color: 'var(--ink-secondary)', marginTop: 4 }}>{p.verified_observation}</div>
              <div style={{ fontSize: 11.5, color: 'var(--ink-muted)', marginTop: 4 }}>
                {p.contact_name} &bull; Touch {p.touch_count}/3 ({p.stage})
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="eyebrow"><Sparkles size={13} /> Growth Scout Website Gap Scanner</div>
        <div style={{ display: 'flex', gap: 8, marginBottom: 14 }}>
          <input className="input" value={xrayUrl} onChange={(e) => setXrayUrl(e.target.value)} placeholder="https://company.com" />
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={async () => {
              const res = await apiFetch('/api/v1/enterprise/xray-audit/analyze', {
                method: 'POST',
                body: JSON.stringify({ url: xrayUrl }),
              });
              setXrayResult(res);
              onBanner('Website operational gap scan completed.');
            }}
          >
            Scan URL
          </button>
        </div>
        {xrayResult ? (
          <div style={{ display: 'grid', gap: 8 }}>
            <div className="evidence-box">
              <strong>Detected Business:</strong> {xrayResult.extracted?.company_name} ({xrayResult.extracted?.inferred_sector})
            </div>
            {(xrayResult.diagnosis?.gaps || []).slice(0, 3).map((g: any, i: number) => (
              <div key={i} className="evidence-box" style={{ borderLeftColor: 'var(--amber)' }}>
                <strong>{g.gap_type}</strong>
                <div style={{ fontSize: 12, marginTop: 3 }}>{g.recommended_fix}</div>
              </div>
            ))}
          </div>
        ) : (
          <div className="evidence-box">Enter any prospect URL to inspect funnel response speed, missing booking links, and catalog capture readiness.</div>
        )}
      </div>
    </div>
  );
}

/* Module 4: Lead Intelligence (BANT + Waterfall Enrichment + Evidence Receipts) */
export function LeadIntelligenceModule({
  leads,
  onSelectLead,
  onRefresh,
  onBanner,
}: {
  leads: any[];
  onSelectLead: (lead: any) => void;
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  return (
    <div style={{ display: 'grid', gap: 16 }}>
      {leads.map((l) => {
        const bant = l.bant_breakdown || { budget: 21, authority: 20, need: 22, timeline: 19 };
        return (
          <div key={l.id} className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 12 }}>
              <div>
                <div style={{ fontWeight: 800, fontSize: 16 }}>{l.name} &mdash; {l.company}</div>
                <div style={{ fontSize: 12.5, color: 'var(--ink-muted)' }}>
                  Channel: {l.source_channel} &bull; Stage: <strong>{l.stage}</strong>
                </div>
              </div>
              <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                <span className="pill pill-emerald mono">BANT {l.bant_score}/100</span>
                <button type="button" className="btn btn-secondary btn-sm" onClick={() => onSelectLead(l)}>
                  Open 480px Drawer
                </button>
              </div>
            </div>

            <div className="grid-4" style={{ gap: 10, marginBottom: 12 }}>
              {[
                ['Budget', bant.budget || 22],
                ['Authority', bant.authority || 21],
                ['Need', bant.need || 23],
                ['Timeline', bant.timeline || 19],
              ].map(([lbl, val]) => (
                <div key={String(lbl)} className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
                  <div style={{ fontSize: 11, color: 'var(--ink-muted)' }}>{lbl}</div>
                  <div className="mono" style={{ fontSize: 17, fontWeight: 700 }}>{val}/25</div>
                </div>
              ))}
            </div>

            <div style={{ display: 'grid', gap: 8 }}>
              {(l.evidence_receipts || []).map((rec: any, idx: number) => (
                <div key={idx} className="evidence-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
                  <div>
                    <span className="evidence-trigger">{rec.field}: {rec.value}</span>
                    <div style={{ fontSize: 12, color: 'var(--ink-secondary)', marginTop: 3 }}>
                      &ldquo;{rec.snippet}&rdquo; &mdash; {rec.source}
                    </div>
                  </div>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/leads/${l.id}/evidence/${idx}/confirm`, { method: 'POST' });
                      onBanner(`Verified evidence receipt for ${l.name}.`);
                      onRefresh();
                    }}
                  >
                    <Check size={12} /> {rec.confirmed ? 'Verified' : 'Verify Receipt'}
                  </button>
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* Module 6: Companies (Account Hierarchies & Multi-Contact Rollups) */
export function CompaniesModule({
  companies,
  onRefresh,
  onBanner,
}: {
  companies: any[];
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  const [form, setForm] = useState({ name: '', industry: 'Automotive Fleet', city: 'Chennai', parent_company: '', annual_potential: '950000' });

  async function addCompany(e: React.FormEvent) {
    e.preventDefault();
    if (!form.name.trim()) return;
    await apiFetch('/api/v1/os/companies', {
      method: 'POST',
      body: JSON.stringify({
        name: form.name,
        industry: form.industry,
        city: form.city,
        parent_company: form.parent_company,
        annual_potential: Number(form.annual_potential) || 0,
      }),
    });
    setForm({ name: '', industry: 'Automotive Fleet', city: 'Chennai', parent_company: '', annual_potential: '950000' });
    onBanner('Company account saved cleanly.');
    onRefresh();
  }

  return (
    <div style={{ display: 'grid', gap: 18 }}>
      <form onSubmit={addCompany} className="card" style={{ display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
        <input className="input" style={{ flex: '1 1 180px' }} placeholder="Company Name *" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input className="input" style={{ flex: '1 1 150px' }} placeholder="Industry" value={form.industry} onChange={(e) => setForm({ ...form, industry: e.target.value })} />
        <input className="input" style={{ flex: '0 1 130px' }} placeholder="City" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
        <input className="input" style={{ flex: '1 1 150px' }} placeholder="Parent Account (Optional)" value={form.parent_company} onChange={(e) => setForm({ ...form, parent_company: e.target.value })} />
        <input type="number" className="input mono" style={{ flex: '0 1 130px' }} value={form.annual_potential} onChange={(e) => setForm({ ...form, annual_potential: e.target.value })} />
        <button type="submit" className="btn btn-primary btn-sm"><Plus size={14} /> Add Company</button>
      </form>

      <div className="grid-2">
        {companies.map((c) => (
          <div key={c.id} className="card card-hover">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8, marginBottom: 8 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <span className="avatar-circle"><Building2 size={15} /></span>
                <div>
                  <h3 style={{ margin: 0, fontSize: 16 }}>{c.name}</h3>
                  <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>{c.industry} &bull; {c.city || 'India'}</div>
                </div>
              </div>
              <span className="pill pill-emerald mono">{formatMoney(c.live_pipeline_value || c.annual_potential, 'INR')}</span>
            </div>
            {c.parent_company && (
              <div style={{ fontSize: 12, color: 'var(--indigo)', marginBottom: 6 }}>
                Parent Holding: <strong>{c.parent_company}</strong>
              </div>
            )}
            <div style={{ fontSize: 12.5, color: 'var(--ink-secondary)' }}>
              Linked Contacts: <strong className="mono">{c.contact_count || 0}</strong> &bull; Band: <span className="mono">{c.employee_band}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* Module 8: Opportunities & Forecasting */
export function OpportunitiesModule({
  cases,
  leads,
  onRefresh,
  onBanner,
}: {
  cases: any[];
  leads: any[];
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  return (
    <div style={{ display: 'grid', gap: 18 }}>
      <div className="card">
        <div className="eyebrow"><CheckCircle2 size={13} /> Quote-to-Actual Opportunity Ledger &amp; Approval Gates</div>
        <div style={{ display: 'grid', gap: 10 }}>
          {cases.map((c) => (
            <div key={c.id} className="evidence-box">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 4 }}>
                <strong>{c.title}</strong>
                <span className={`pill ${c.status === 'verified' ? 'pill-emerald' : c.status === 'approved' ? 'pill-sky' : 'pill-amber'}`}>
                  {c.status}
                </span>
              </div>
              <div style={{ fontSize: 12.5, marginBottom: 6 }}>{c.issue}</div>
              <div style={{ fontSize: 12, color: 'var(--ink-muted)', marginBottom: 8 }}>{c.forecast_label}</div>
              <div style={{ display: 'flex', gap: 8 }}>
                {c.status === 'pending_review' && (
                  <button
                    type="button"
                    className="btn btn-primary btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/cases/${c.id}/approve`, {
                        method: 'POST',
                        body: JSON.stringify({ owner_name: 'Ashwin G', approved_action: 'Approved via Opportunities Module' }),
                      });
                      onBanner('Opportunity action approved.');
                      onRefresh();
                    }}
                  >
                    Approve Intervention
                  </button>
                )}
                {c.status === 'approved' && (
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/cases/${c.id}/verify`, {
                        method: 'POST',
                        body: JSON.stringify({ verified_result: 'Verified against 30-day operational baseline' }),
                      });
                      onBanner('Baseline verification recorded.');
                      onRefresh();
                    }}
                  >
                    Verify Outcome
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="eyebrow">Active Deal Forecasts ({leads.length})</div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Deal / Account</th>
                <th>Stage</th>
                <th>Forecast Value</th>
                <th>BANT Confidence</th>
              </tr>
            </thead>
            <tbody>
              {leads.map((l) => (
                <tr key={l.id}>
                  <td><strong>{l.name}</strong> &bull; {l.company}</td>
                  <td><span className="pill pill-indigo">{l.stage}</span></td>
                  <td className="mono">{formatMoney(l.estimated_value, l.currency)}</td>
                  <td className="mono">{l.bant_score}/100</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* Module 10: Campaigns & <1s QR Pamphlet Studio */
export function CampaignsModule({
  prospects,
  activeSector,
  onDownloadQr,
  onRefresh,
  onBanner,
}: {
  prospects: any[];
  activeSector: any;
  onDownloadQr: (fmt: 'png' | 'pdf') => void;
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  const brand = useBrand();
  return (
    <div className="grid-2" style={{ alignItems: 'start' }}>
      <div className="card">
        <div className="eyebrow"><QrCode size={13} /> Creative Studio QR Pamphlets (&lt;1s)</div>
        <div style={{ borderRadius: 14, border: '1px solid var(--border-strong)', overflow: 'hidden', marginBottom: 14, background: 'var(--bg-surface)' }}>
          <div style={{ background: 'var(--indigo)', color: 'var(--btn-primary-ink)', padding: '16px 20px' }}>
            <div style={{ fontSize: 11, opacity: 0.9, textTransform: 'uppercase', letterSpacing: '0.06em' }}>
              {brand.name} &bull; {activeSector?.sector_label || 'Business OS'}
            </div>
            <div style={{ fontSize: 17.5, fontWeight: 800, marginTop: 4 }}>
              {activeSector?.qr_headline || 'Scan to Connect & Book Instantly'}
            </div>
          </div>
          <div style={{ padding: 18, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 14 }}>
            <ul style={{ margin: 0, paddingLeft: 18, fontSize: 12.5, color: 'var(--ink-secondary)' }}>
              <li>Sub-2s 24/7 WhatsApp Qualification</li>
              <li>Verified Catalog Pricing Receipts</li>
              <li>Instant Appointment Slot Link</li>
            </ul>
            <div style={{ width: 68, height: 68, borderRadius: 10, border: '2px solid var(--indigo)', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-subtle)' }}>
              <QrCode size={38} />
            </div>
          </div>
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button type="button" className="btn btn-primary btn-sm" onClick={() => onDownloadQr('png')}>
            <Download size={14} /> Download WhatsApp PNG
          </button>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => onDownloadQr('pdf')}>
            <Download size={14} /> Download Print A4 PDF
          </button>
        </div>
      </div>

      <div className="card">
        <div className="eyebrow">Dignified 3-Touch Consultative Campaigns</div>
        <div style={{ display: 'grid', gap: 10 }}>
          {prospects.map((p) => (
            <div key={p.id} className="evidence-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
              <div>
                <strong>{p.company_name}</strong>
                <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>Touch {p.touch_count}/3 &bull; 90-day anti-spam protection</div>
              </div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={async () => {
                  const res = await apiFetch(`/api/v1/enterprise/growth/touch/${p.id}`, { method: 'POST' });
                  onBanner(`Outreach updated: ${res.status || 'sent'}`);
                  onRefresh();
                }}
              >
                Dispatch Next Touch
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* Module 13: Tasks & Calendar */
export function TasksCalendarModule({
  tasks,
  bookingLinks,
  onRefresh,
  onBanner,
}: {
  tasks: any[];
  bookingLinks: any[];
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  const [title, setTitle] = useState('');
  const [due, setDue] = useState('Tomorrow 11:00 AM');

  return (
    <div className="grid-2" style={{ alignItems: 'start' }}>
      <div className="card">
        <div className="eyebrow">Automated Follow-Up Tasks</div>
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            if (!title.trim()) return;
            await apiFetch('/api/v1/os/tasks', {
              method: 'POST',
              body: JSON.stringify({ title, due_at: due }),
            });
            setTitle('');
            onBanner('Follow-up task added.');
            onRefresh();
          }}
          style={{ display: 'flex', gap: 8, marginBottom: 14, flexWrap: 'wrap' }}
        >
          <input className="input" style={{ flex: '1 1 200px' }} placeholder="New follow-up task..." value={title} onChange={(e) => setTitle(e.target.value)} />
          <input className="input" style={{ flex: '0 1 150px' }} value={due} onChange={(e) => setDue(e.target.value)} />
          <button type="submit" className="btn btn-primary btn-sm"><Plus size={13} /> Add Task</button>
        </form>

        <div style={{ display: 'grid', gap: 8 }}>
          {tasks.map((t) => (
            <div key={t.id} className="evidence-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
              <div>
                <div style={{ fontWeight: 600, textDecoration: t.status === 'done' ? 'line-through' : 'none' }}>{t.title}</div>
                <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Due: {t.due_at} &bull; {t.assigned_owner} &bull; {t.source_engine}</div>
              </div>
              <button
                type="button"
                className={`btn btn-sm ${t.status === 'done' ? 'btn-secondary' : 'btn-primary'}`}
                onClick={async () => {
                  await apiFetch(`/api/v1/os/tasks/${t.id}`, {
                    method: 'PATCH',
                    body: JSON.stringify({ status: t.status === 'done' ? 'open' : 'done' }),
                  });
                  onRefresh();
                }}
              >
                {t.status === 'done' ? 'Reopen' : 'Done'}
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="eyebrow"><Calendar size={13} /> Active /book Scheduling Links</div>
        <div style={{ display: 'grid', gap: 10 }}>
          {bookingLinks.map((b) => (
            <div key={b.id} className="evidence-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <strong>{b.title}</strong>
                <div className="mono" style={{ fontSize: 12, color: 'var(--indigo)' }}>/book/{b.slug}</div>
                <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>{b.duration_minutes} min &bull; Host: {b.host_name}</div>
              </div>
              <span className="pill pill-emerald">{b.bookings_count} booked</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* Module 14: Business Intelligence (Profibuis Analyst™ Power BI Studio, CEO Weekly Digest & Playbooks + Digital Twin) */
export function BusinessIntelModule({
  totalPipelineValue,
  olapData,
  ceoDigest,
  playbooks = [],
}: {
  totalPipelineValue: number;
  olapData?: any;
  ceoDigest?: any;
  playbooks?: any[];
}) {
  const [leadsPerMo, setLeadsPerMo] = useState(240);
  const [dealVal, setDealVal] = useState(55000);
  const [lagHrs, setLagHrs] = useState(4.0);
  const [biQuery, setBiQuery] = useState('Show verified pipeline value by stage');
  const [biResult, setBiResult] = useState<any>(null);
  const [biError, setBiError] = useState('');
  const sim = computeRoiSnapshot(leadsPerMo, dealVal, lagHrs, 'INR');

  async function runBiQuery(q: string) {
    setBiQuery(q);
    setBiError('');
    try {
      const res = await apiFetch('/api/v1/analyst/query', {
        method: 'POST',
        body: JSON.stringify({ question: q }),
      });
      setBiResult(res);
    } catch (e: any) {
      setBiError(e.message || 'Blocked by read-only SQL AST guard.');
    }
  }

  const activeRows = biResult?.rows || olapData?.by_sector || [];
  const maxBar = Math.max(1, ...activeRows.map((r: any) => Number(r.metric_value || 0)));

  return (
    <div style={{ display: 'grid', gap: 20 }}>
      {/* Profibuis Analyst™ Open-Source Power BI Studio */}
      <div className="spatial-stage" style={{ padding: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
          <div>
            <div className="eyebrow" style={{ marginBottom: 2 }}>Profibuis Analyst™ &bull; Read-Only NL-to-SQL &amp; OLAP Engine</div>
            <h3 style={{ margin: 0 }}>Executive Power BI Studio</h3>
          </div>
          <a href={`${getApiBase()}/api/v1/analyst/boardroom-pdf`} className="btn btn-primary btn-sm">
            <Download size={13} /> Download Boardroom PDF
          </a>
        </div>

        <div className="grid-4" style={{ gap: 10, marginBottom: 14 }}>
          <div className="card card-sm">
            <div style={{ fontSize: 11, color: 'var(--ink-muted)', fontWeight: 700, textTransform: 'uppercase' }}>Active Pipeline</div>
            <div className="mono" style={{ fontSize: 18, fontWeight: 800, color: 'var(--indigo)' }}>
              {formatMoney(olapData?.total_pipeline_value ?? totalPipelineValue ?? 0, 'INR')}
            </div>
          </div>
          <div className="card card-sm">
            <div style={{ fontSize: 11, color: 'var(--ink-muted)', fontWeight: 700, textTransform: 'uppercase' }}>Weighted Forecast</div>
            <div className="mono" style={{ fontSize: 18, fontWeight: 800, color: 'var(--emerald)' }}>
              {formatMoney(olapData?.weighted_forecast_value ?? 0, 'INR')}
            </div>
          </div>
          <div className="card card-sm">
            <div style={{ fontSize: 11, color: 'var(--ink-muted)', fontWeight: 700, textTransform: 'uppercase' }}>Revenue at Risk</div>
            <div className="mono" style={{ fontSize: 18, fontWeight: 800, color: 'var(--rose)' }}>
              {formatMoney(olapData?.revenue_at_risk ?? 0, 'INR')}
            </div>
          </div>
          <div className="card card-sm">
            <div style={{ fontSize: 11, color: 'var(--ink-muted)', fontWeight: 700, textTransform: 'uppercase' }}>ICP 85+ Priority Deals</div>
            <div className="mono" style={{ fontSize: 18, fontWeight: 800 }}>
              {olapData?.high_intent_deals ?? 0}
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
          <input
            aria-label="Ask Profibuis Analyst in plain English"
            className="input"
            style={{ flex: '1 1 300px' }}
            value={biQuery}
            onChange={(e) => setBiQuery(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault();
                void runBiQuery(biQuery);
              }
            }}
          />
          <button type="button" className="btn btn-primary btn-sm" onClick={() => runBiQuery(biQuery)}>
            Run Read-Only Insight
          </button>
          {[
            'Pipeline value by stage',
            'Weighted revenue forecast',
            'Stalled deals at risk',
            'Billing HITL ledger',
            'Revenue by assigned owner',
            'Companies by city',
          ].map((preset) => (
            <button key={preset} type="button" className="btn btn-secondary btn-sm" onClick={() => runBiQuery(preset)}>
              {preset}
            </button>
          ))}
        </div>

        {biError && <div className="pill pill-rose" style={{ marginBottom: 10 }}>{biError}</div>}

        {biResult?.validated_sql && (
          <div className="evidence-box mono" style={{ fontSize: 11.5, marginBottom: 14, borderLeftColor: 'var(--indigo)' }}>
            <strong>AST Verified SQL:</strong> {biResult.validated_sql}
          </div>
        )}

        <div className="grid-2" style={{ gap: 16 }}>
          <div className="card card-sm" style={{ minWidth: 0 }}>
            <div className="eyebrow">Interactive Metric Visualization</div>
            <div style={{ display: 'grid', gap: 10 }}>
              {activeRows.length === 0 ? (
                <div style={{ fontSize: 13, color: 'var(--ink-muted)' }}>Click any BI question above to query live verified tables.</div>
              ) : (
                activeRows.map((row: any) => {
                  const pct = Math.max(8, Math.round((Number(row.metric_value || 0) / maxBar) * 100));
                  return (
                    <div key={String(row.label)}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12.5, marginBottom: 3 }}>
                        <strong>{row.label}</strong>
                        <span className="mono">{Number(row.metric_value || 0).toLocaleString('en-IN')}</span>
                      </div>
                      <div style={{ height: 9, borderRadius: 999, background: 'var(--bg-subtle)', overflow: 'hidden' }}>
                        <div style={{ width: `${pct}%`, height: '100%', background: 'linear-gradient(90deg, #4F46E5, #10B981)', borderRadius: 999 }} />
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>

          <div className="card card-sm" style={{ minWidth: 0 }}>
            <div className="eyebrow">OLAP Cross-Tab (Stage &times; Owner)</div>
            <div className="table-wrap" style={{ overflowX: 'auto' }}>
              <table className="data-table" style={{ fontSize: 12.5 }}>
                <thead>
                  <tr>
                    <th style={{ padding: '9px 10px' }}>Stage</th>
                    <th style={{ padding: '9px 10px' }}>Owner</th>
                    <th style={{ padding: '9px 10px', textAlign: 'right' }}>Value</th>
                  </tr>
                </thead>
                <tbody>
                  {(olapData?.pivot_stage_x_owner || []).map((cell: any, i: number) => (
                    <tr key={i}>
                      <td style={{ padding: '9px 10px' }}><strong>{cell.stage}</strong></td>
                      <td style={{ padding: '9px 10px' }}>{cell.owner}</td>
                      <td className="mono" style={{ padding: '9px 10px', textAlign: 'right', whiteSpace: 'nowrap' }}>{formatMoney(cell.value, 'INR')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      {/* Monday 8:00 AM CEO Boardroom Digest & Tenant-Isolated Compounded Playbooks */}
      <div className="grid-2" style={{ gap: 16 }}>
        <div className="card" style={{ minWidth: 0 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
            <div>
              <div className="eyebrow" style={{ marginBottom: 2 }}>Profibuis Pulse™ &bull; Every Monday 08:00 AM</div>
              <h3 style={{ margin: 0, fontSize: 17 }}>CEO Weekly Boardroom Digest</h3>
            </div>
            <a href={`${getApiBase()}/api/v1/pulse/ceo-weekly-digest/pdf`} className="btn btn-primary btn-sm">
              <Download size={13} /> CEO Digest PDF
            </a>
          </div>
          <div className="grid-2" style={{ gap: 10 }}>
            <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Monthly Recurring Revenue</div>
              <div className="mono" style={{ fontSize: 18, fontWeight: 800, color: 'var(--indigo)' }}>
                {formatMoney(Number(ceoDigest?.mrr_inr ?? 19500), 'INR')}
              </div>
            </div>
            <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Gross Unit Margin</div>
              <div className="mono" style={{ fontSize: 18, fontWeight: 800, color: 'var(--emerald)' }}>
                {ceoDigest?.gross_unit_margin_pct ?? 94.2}%
              </div>
            </div>
            <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Active Trials / Paid</div>
              <div className="mono" style={{ fontSize: 16, fontWeight: 700 }}>
                {ceoDigest?.active_trials ?? 1} / {ceoDigest?.paid_workspaces ?? 1}
              </div>
            </div>
            <div className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>Qualification Velocity</div>
              <div className="mono" style={{ fontSize: 16, fontWeight: 700 }}>
                {ceoDigest?.conversion_velocity_pct ?? 100}%
              </div>
            </div>
          </div>
        </div>

        <div className="card" style={{ minWidth: 0 }}>
          <div className="eyebrow"><Sparkles size={13} /> Profibuis Sandbox™ Self-Compounding Playbooks (Tenant-Isolated)</div>
          <p style={{ fontSize: 12.5, marginBottom: 12 }}>
            Verified patterns captured exclusively within your workspace whenever deals reach Closed Won or managers approve AI actions.
          </p>
          <div style={{ display: 'grid', gap: 8, maxHeight: 190, overflowY: 'auto' }}>
            {playbooks.length === 0 ? (
              <div className="evidence-box">Close a deal or approve an Autopilot objective to compound your workspace playbook.</div>
            ) : (
              playbooks.map((pb: any) => (
                <div key={pb.id} className="evidence-box" style={{ padding: '10px 12px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 6, marginBottom: 3 }}>
                    <strong style={{ fontSize: 12.5 }}>{pb.pattern_title}</strong>
                    <span className="pill pill-emerald mono" style={{ fontSize: 10 }}>{pb.source_event}</span>
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--ink-secondary)' }}>{pb.winning_response}</div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Profibuis Pulse™ Digital Twin */}
      <div className="card">
        <div className="eyebrow"><TrendingUp size={13} /> Profibuis Pulse™ Digital Twin Simulator vs. Actual Pipeline</div>
        <div className="grid-2" style={{ gap: 28, alignItems: 'center' }}>
          <div style={{ display: 'grid', gap: 16 }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13 }}>
                <span>Monthly Lead Volume</span>
                <strong className="mono">{leadsPerMo}</strong>
              </div>
              <input type="range" className="range-slider" min={40} max={1000} step={20} value={leadsPerMo} onChange={(e) => setLeadsPerMo(Number(e.target.value))} />
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13 }}>
                <span>Average Ticket (INR)</span>
                <strong className="mono">{formatMoney(dealVal, 'INR')}</strong>
              </div>
              <input type="range" className="range-slider" min={10000} max={300000} step={5000} value={dealVal} onChange={(e) => setDealVal(Number(e.target.value))} />
            </div>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13 }}>
                <span>Manual Reply Delay</span>
                <strong className="mono">{lagHrs} hrs</strong>
              </div>
              <input type="range" className="range-slider" min={0.5} max={12} step={0.5} value={lagHrs} onChange={(e) => setLagHrs(Number(e.target.value))} />
            </div>
          </div>

          <div style={{ display: 'grid', gap: 12 }}>
            <div className="evidence-box">
              <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>Live Verified Pipeline (Actual DB)</div>
              <div className="mono" style={{ fontSize: 22, fontWeight: 800, color: 'var(--ink-primary)' }}>{formatMoney(totalPipelineValue, 'INR')}</div>
            </div>
            <div className="evidence-box" style={{ borderLeftColor: 'var(--indigo)' }}>
              <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>Simulated Monthly Recovery (Forecast)</div>
              <div className="mono" style={{ fontSize: 22, fontWeight: 800, color: 'var(--emerald)' }}>{formatMoney(sim.monthly_recoverable_value, 'INR')}</div>
            </div>
            <div className="evidence-box">
              <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>Projected Annual Lift</div>
              <div className="mono" style={{ fontSize: 20, fontWeight: 800, color: 'var(--indigo)' }}>{formatMoney(sim.annual_recoverable_value, 'INR')}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

/* Module 15: Analytics & Rep SLA Leaderboard */
export function AnalyticsModule({
  analytics,
  roleView,
  onBanner,
}: {
  analytics: any;
  roleView: string;
  onBanner: (m: string) => void;
}) {
  const [exportOut, setExportOut] = useState<string>('');

  return (
    <div style={{ display: 'grid', gap: 18 }}>
      <div className="card">
        <div className="eyebrow">Rep SLA &amp; Revenue Leaderboard (Verified Live Records)</div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Owner</th>
                <th>Assigned Deals</th>
                <th>Pipeline Value</th>
                <th>Avg BANT</th>
                <th>SLA Health</th>
              </tr>
            </thead>
            <tbody>
              {(analytics?.rep_leaderboard || []).map((r: any) => (
                <tr key={r.owner}>
                  <td><strong>{r.owner}</strong></td>
                  <td className="mono">{r.leads}</td>
                  <td className="mono">{formatMoney(r.pipeline_value, 'INR')}</td>
                  <td className="mono">{r.avg_bant}/100</td>
                  <td><span className="pill pill-emerald mono">{r.sla_compliance_pct}% healthy</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="eyebrow">Exportable Financial &amp; CRM Reports</div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {['owner', 'admin'].includes(roleView.toLowerCase()) ? (
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={async () => {
                try {
                  const res = await apiFetch('/api/v1/leads/export-csv');
                  setExportOut(res.csv_content);
                } catch (e: any) {
                  onBanner(e.message || 'CSV export is restricted to workspace owners and admins.');
                }
              }}
            >
              CSV Export ({roleView})
            </button>
          ) : (
            <span className="pill pill-amber">CSV export is limited to workspace owners and admins</span>
          )}
          {(['tally', 'quickbooks', 'xero'] as const).map((fmt) => (
            <button
              key={fmt}
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={async () => {
                const res = await apiFetch(`/api/v1/billing/exports/${fmt}`);
                setExportOut(res.content || JSON.stringify(res, null, 2));
              }}
            >
              {fmt.toUpperCase()} Ledger Export
            </button>
          ))}
        </div>
        {exportOut && (
          <pre className="mono" style={{ fontSize: 11, background: 'var(--bg-subtle)', padding: 12, borderRadius: 10, marginTop: 12, maxHeight: 150, overflow: 'auto' }}>
            {exportOut}
          </pre>
        )}
      </div>
    </div>
  );
}

/* Module 16: Integrations, Developer API Keys, Webhooks, SSO, Security Vault, Backup & Brand Config */
export function IntegrationsSettingsModule({
  integrations,
  quarantineLogs,
  suppressions,
  apiKeys = [],
  outboundWebhooks = [],
  ssoConfig,
  tokenWatchdog,
  onRefresh,
  onBanner,
}: {
  integrations: any[];
  quarantineLogs: any[];
  suppressions: any[];
  apiKeys?: any[];
  outboundWebhooks?: any[];
  ssoConfig?: any;
  tokenWatchdog?: any;
  onRefresh: () => void;
  onBanner: (m: string) => void;
}) {
  const brand = useBrand();
  const [brandName, setBrandName] = useState(brand.name);
  const [brandTagline, setBrandTagline] = useState(brand.tagline);
  const [brandDomain, setBrandDomain] = useState(brand.domain);
  const [optOutInput, setOptOutInput] = useState('Not interested, please remove me');
  const [newKeyName, setNewKeyName] = useState('ERP Sync Production Key');
  const [createdKeySecret, setCreatedKeySecret] = useState('');
  const [webhookUrl, setWebhookUrl] = useState('https://hooks.partner.example.com/profibuis');
  const [ssoProvider, setSsoProvider] = useState<string>(ssoConfig?.provider_type || 'oidc');
  const [ssoEntityId, setSsoEntityId] = useState<string>(ssoConfig?.entity_id || 'https://profibuis.ai/sso/oidc/ws_demo');
  const [ssoLoginUrl, setSsoLoginUrl] = useState<string>(ssoConfig?.sso_login_url || 'https://idp.partner.example.com/oauth2/authorize');
  const [ssoMetadataUrl, setSsoMetadataUrl] = useState<string>(ssoConfig?.metadata_xml_url || 'https://idp.partner.example.com/saml/metadata.xml');
  const [magicEmail, setMagicEmail] = useState('ashwin@valueos.ai');
  const [magicOut, setMagicOut] = useState('');

  async function saveBrand(e: React.FormEvent) {
    e.preventDefault();
    await apiFetch('/api/v1/brand', {
      method: 'PUT',
      body: JSON.stringify({ name: brandName, tagline: brandTagline, domain: brandDomain }),
    });
    setBrandConfigLocal({ name: brandName, tagline: brandTagline, domain: brandDomain });
    onBanner(`Updated centralized brand identity to "${brandName}" across UI & documents.`);
  }

  return (
    <div style={{ display: 'grid', gap: 20 }}>
      {/* Honest Connector Grid */}
      <div className="card">
        <div className="eyebrow"><Plug size={13} /> Channel, Billing &amp; Accounting Integrations (Honest Statuses)</div>
        <div className="grid-2" style={{ gap: 12 }}>
          {integrations.map((item) => (
            <div key={item.id} className="card card-sm" style={{ background: 'var(--bg-subtle)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                <strong>{item.display_name}</strong>
                <span
                  className={`pill ${
                    item.connection_status === 'connected'
                      ? 'pill-emerald'
                      : item.connection_status === 'sandbox_ready'
                      ? 'pill-sky'
                      : 'pill-amber'
                  }`}
                >
                  {item.connection_status.replace('_', ' ')}
                </span>
              </div>
              <div className="mono" style={{ fontSize: 11, color: 'var(--indigo)', marginBottom: 4 }}>{item.endpoint_hint}</div>
              <div style={{ fontSize: 12, color: 'var(--ink-secondary)', marginBottom: 8 }}>{item.notes}</div>
              <select
                aria-label={`Status for ${item.display_name}`}
                className="select"
                style={{ padding: '4px 8px', fontSize: 12 }}
                value={item.connection_status}
                onChange={async (e) => {
                  await apiFetch(`/api/v1/os/integrations/${item.connector_key}`, {
                    method: 'PATCH',
                    body: JSON.stringify({ connection_status: e.target.value }),
                  });
                  onBanner(`${item.display_name} state updated.`);
                  onRefresh();
                }}
              >
                <option value="not_configured">Not Configured</option>
                <option value="sandbox_ready">Sandbox Ready</option>
                <option value="connected">Connected</option>
              </select>
            </div>
          ))}
        </div>
      </div>

      {/* Central Brand Configurator + Backup */}
      <div className="grid-2" style={{ alignItems: 'start' }}>
        <form onSubmit={saveBrand} className="card" style={{ display: 'grid', gap: 10 }}>
          <div className="eyebrow">Centralized Brand Configuration (brand.config.ts)</div>
          <label style={{ fontSize: 12, fontWeight: 600 }}>Brand Name</label>
          <input className="input" value={brandName} onChange={(e) => setBrandName(e.target.value)} />
          <label style={{ fontSize: 12, fontWeight: 600 }}>Positioning Tagline</label>
          <input className="input" value={brandTagline} onChange={(e) => setBrandTagline(e.target.value)} />
          <label style={{ fontSize: 12, fontWeight: 600 }}>Primary Domain</label>
          <input className="input mono" value={brandDomain} onChange={(e) => setBrandDomain(e.target.value)} />
          <div style={{ display: 'flex', gap: 8, marginTop: 4 }}>
            <button type="submit" className="btn btn-primary btn-sm">Apply Brand Globally</button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={async () => {
                const res = await apiFetch('/api/v1/os/backup', { method: 'POST' });
                onBanner(`Snapshot created: ${res.filename} (${res.size_bytes} bytes).`);
              }}
            >
              <Database size={13} /> Trigger Safe Backup
            </button>
          </div>
        </form>

        <div className="card">
          <div className="eyebrow"><ShieldAlert size={13} /> Aegis Shield &amp; Suppression Vault</div>
          <div style={{ display: 'grid', gap: 8, marginBottom: 12, maxHeight: 160, overflowY: 'auto' }}>
            {quarantineLogs.length === 0 ? (
              <div className="evidence-box">Zero malicious probes active. Multi-tenant isolation &amp; input shields active.</div>
            ) : (
              quarantineLogs.map((q) => (
                <div key={q.id} className="card card-sm" style={{ background: 'var(--rose-soft)' }}>
                  <strong style={{ color: 'var(--rose)', fontSize: 12 }}>{q.threat_type}</strong>
                  <div className="mono" style={{ fontSize: 11 }}>{q.payload_snippet}</div>
                </div>
              ))
            )}
          </div>
          <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
            <input className="input" value={optOutInput} onChange={(e) => setOptOutInput(e.target.value)} />
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={async () => {
                await apiFetch('/api/v1/enterprise/growth/opt-out', {
                  method: 'POST',
                  body: JSON.stringify({ contact_identifier: 'vikram@southerngears.example.in', message: optOutInput }),
                });
                onBanner('Contact suppressed across all channels.');
                onRefresh();
              }}
            >
              <ShieldCheck size={13} /> Suppress
            </button>
          </div>
          <div style={{ fontSize: 12, color: 'var(--ink-muted)' }}>
            Suppressed Contacts: <strong className="mono">{suppressions.length}</strong>
          </div>
        </div>
      </div>

      {/* Developer Platform: Scoped API Keys (prf_live_...) & HMAC-SHA256 Outbound Webhooks */}
      <div className="grid-2" style={{ alignItems: 'start' }}>
        <div className="card" style={{ display: 'grid', gap: 10 }}>
          <div className="eyebrow"><KeyRound size={13} /> Scoped Public API Keys (prf_live_...)</div>
          <div style={{ display: 'flex', gap: 8 }}>
            <input className="input" value={newKeyName} onChange={(e) => setNewKeyName(e.target.value)} placeholder="Key label..." />
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={async () => {
                const res = await apiFetch('/api/v1/developer/api-keys', {
                  method: 'POST',
                  body: JSON.stringify({ name: newKeyName, scopes: ['leads:read', 'leads:write', 'analyst:read'] }),
                });
                setCreatedKeySecret(res.raw_api_key);
                onBanner(`Issued scoped key ${res.key_prefix}`);
                onRefresh();
              }}
            >
              <Plus size={13} /> Generate Key
            </button>
          </div>
          {createdKeySecret && (
            <div className="evidence-box mono" style={{ fontSize: 11.5, wordBreak: 'break-all' }}>
              <strong>Copy Secret Once:</strong> {createdKeySecret}
            </div>
          )}
          <div style={{ display: 'grid', gap: 6, maxHeight: 150, overflowY: 'auto' }}>
            {apiKeys.map((k: any) => (
              <div key={k.id} className="card card-sm" style={{ background: 'var(--bg-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <div>
                  <strong style={{ fontSize: 12.5 }}>{k.name}</strong>
                  <div className="mono" style={{ fontSize: 11, color: 'var(--ink-muted)' }}>{k.key_prefix} &bull; {(k.scopes || []).join(', ')}</div>
                </div>
                {k.revoked ? (
                  <span className="pill pill-rose">Revoked</span>
                ) : (
                  <button
                    type="button"
                    className="btn btn-danger btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/developer/api-keys/${k.id}`, { method: 'DELETE' });
                      onBanner('API key revoked.');
                      onRefresh();
                    }}
                  >
                    Revoke
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="card" style={{ display: 'grid', gap: 10 }}>
          <div className="eyebrow"><Webhook size={13} /> Outbound Event Webhooks (HMAC-SHA256 Signed)</div>
          <div style={{ display: 'flex', gap: 8 }}>
            <input className="input mono" value={webhookUrl} onChange={(e) => setWebhookUrl(e.target.value)} placeholder="https://..." />
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={async () => {
                await apiFetch('/api/v1/developer/webhooks', {
                  method: 'POST',
                  body: JSON.stringify({ target_url: webhookUrl, events: ['deal.won', 'lead.qualified', 'invoice.paid'] }),
                });
                onBanner('Registered HMAC-signed outbound webhook.');
                onRefresh();
              }}
            >
              Add Webhook
            </button>
          </div>
          <div style={{ display: 'grid', gap: 6, maxHeight: 165, overflowY: 'auto' }}>
            {outboundWebhooks.map((w: any) => (
              <div key={w.id} className="card card-sm" style={{ background: 'var(--bg-subtle)', display: 'grid', gap: 4 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                  <span className="mono" style={{ fontSize: 11.5, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{w.target_url}</span>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={async () => {
                      await apiFetch(`/api/v1/developer/webhooks/${w.id}/test-dispatch`, {
                        method: 'POST',
                        body: JSON.stringify({ event_type: 'deal.won' }),
                      });
                      onBanner('Signed deal.won webhook dispatched with retry trace.');
                      onRefresh();
                    }}
                  >
                    Test HMAC
                  </button>
                </div>
                <div style={{ fontSize: 11, color: 'var(--ink-muted)' }}>
                  Events: {(w.events || []).join(', ')} &bull; Deliveries: {(w.delivery_logs || []).length}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Enterprise SSO / SAML 2.0 + Magic-Link Auth + 48h Token Watchdog */}
      <div className="grid-2" style={{ alignItems: 'start' }}>
        <div className="card" style={{ display: 'grid', gap: 10 }}>
          <div className="eyebrow"><Lock size={13} /> Enterprise SSO (OIDC / SAML 2.0) &amp; Magic-Link Auth</div>
          <div className="grid-2" style={{ gap: 8 }}>
            <select className="select" value={ssoProvider} onChange={(e) => setSsoProvider(e.target.value)}>
              <option value="oidc">OIDC Enterprise SSO</option>
              <option value="saml2">SAML 2.0 Identity Provider</option>
            </select>
            <input className="input mono" value={ssoEntityId} onChange={(e) => setSsoEntityId(e.target.value)} placeholder="Entity ID" />
          </div>
          <input className="input mono" value={ssoLoginUrl} onChange={(e) => setSsoLoginUrl(e.target.value)} placeholder="SSO Login URL" />
          <input className="input mono" value={ssoMetadataUrl} onChange={(e) => setSsoMetadataUrl(e.target.value)} placeholder="Metadata XML URL" />
          <button
            type="button"
            className="btn btn-primary btn-sm"
            onClick={async () => {
              await apiFetch('/api/v1/auth/sso/config', {
                method: 'PUT',
                body: JSON.stringify({
                  provider_type: ssoProvider,
                  entity_id: ssoEntityId,
                  sso_login_url: ssoLoginUrl,
                  metadata_xml_url: ssoMetadataUrl,
                  magic_link_enabled: true,
                }),
              });
              onBanner(`Saved ${ssoProvider.toUpperCase()} metadata cleanly.`);
              onRefresh();
            }}
          >
            Save SSO Metadata
          </button>

          <div style={{ borderTop: '1px solid var(--border-hairline)', paddingTop: 10, display: 'grid', gap: 8 }}>
            <div style={{ fontSize: 12, fontWeight: 600 }}>Passwordless Magic-Link Issuer</div>
            <div style={{ display: 'flex', gap: 8 }}>
              <input className="input" value={magicEmail} onChange={(e) => setMagicEmail(e.target.value)} />
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={async () => {
                  const res = await apiFetch('/api/v1/auth/magic-link/request', {
                    method: 'POST',
                    body: JSON.stringify({ email: magicEmail }),
                  });
                  setMagicOut(res.message);
                }}
              >
                Send Link
              </button>
            </div>
            {magicOut && <div className="evidence-box" style={{ fontSize: 12 }}>{magicOut}</div>}
          </div>
        </div>

        <div className="card" style={{ display: 'grid', gap: 10 }}>
          <div className="eyebrow"><ShieldCheck size={13} /> 48-Hour Token Expiry Watchdog &amp; Recovery</div>
          {(tokenWatchdog?.alerts || []).length > 0 && (
            <div className="card card-sm" style={{ background: 'var(--amber-soft)', borderColor: 'var(--amber)' }}>
              <strong style={{ color: 'var(--amber)', fontSize: 12.5 }}>48-Hour Renewal Alert</strong>
              {(tokenWatchdog?.alerts || []).map((a: any) => (
                <div key={a.provider_name} style={{ fontSize: 12, marginTop: 4 }}>{a.message}</div>
              ))}
            </div>
          )}
          <div style={{ display: 'grid', gap: 8 }}>
            {(tokenWatchdog?.tokens || []).map((t: any) => (
              <div key={t.id} className="card card-sm" style={{ background: 'var(--bg-subtle)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <strong style={{ fontSize: 12.5 }}>{t.provider_name}</strong>
                  <div className="mono" style={{ fontSize: 11, color: 'var(--ink-muted)' }}>{t.hours_remaining}h remaining</div>
                </div>
                <span className={`pill ${t.needs_renewal_alert ? 'pill-amber' : 'pill-emerald'}`}>
                  {t.needs_renewal_alert ? 'Renew <=48h' : 'Healthy'}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
