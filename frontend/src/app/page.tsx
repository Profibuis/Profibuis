'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  ArrowRight,
  BarChart3,
  Bot,
  Check,
  CheckCircle2,
  ChevronDown,
  CreditCard,
  Layers,
  Lock,
  Play,
  Rocket,
  ShieldCheck,
  Sparkles,
  Wand2,
  Zap,
} from 'lucide-react';
import { Navbar } from '@/components/Navbar';
import { LiveAgentChoreography } from '@/components/LiveAgentChoreography';
import { AgentConstellation } from '@/components/AgentConstellation';
import { ProfibuisTeri } from '@/components/ProfibuisTeri';
import { apiFetch, formatMoney, getApiBase } from '@/lib/api';
import { buildClientPricing } from '@/lib/catalog';

interface MetaTelemetry {
  active_leads?: number;
  opportunity_cases?: number;
  xray_traces?: number;
  median_qualification_latency?: string;
}

interface PricingTier {
  id: string;
  code: string;
  name: string;
  billing_cycle: string;
  max_users: number;
  price?: number;
  amount?: number;
  badge: string;
  highlights: string[];
}

interface BlueprintData {
  sector_key: string;
  sector_label: string;
  stages: string[];
  fields: string[];
  bant_rules?: {
    budget?: string;
    authority?: string;
    need?: string;
    timeline?: string;
  };
  client_bot?: {
    bot_name?: string;
    bot_role?: string;
    bot_greeting?: string;
  };
}

const DOMAIN_QUICK_PICKS = [
  'Automobile Dealership',
  'Dental & Healthcare Clinic',
  'Real Estate & Luxury Villas',
  'B2B SaaS & IT Services',
  'Solar EPC & Clean Energy',
  'Boutique & Custom Apparel',
];

const FEATURE_CARDS = [
  {
    title: 'AI-Powered Growth Engine',
    desc: 'Find high-fit B2B prospects, qualify inbound leads in seconds, and route opportunities automatically.',
    gradient: 'linear-gradient(135deg, #6D28D9, #D946EF)',
    accent: 'rgba(217, 70, 239, 0.35)',
    icon: Rocket,
    href: '#blueprint',
    cta: 'Try Blueprint Creator',
  },
  {
    title: 'Advanced Analytics',
    desc: 'Built-in real-time OLAP analytics studio with weighted pipeline forecasts and boardroom PDFs.',
    gradient: 'linear-gradient(135deg, #2563EB, #22D3EE)',
    accent: 'rgba(59, 130, 246, 0.35)',
    icon: BarChart3,
    href: '/sandbox/',
    cta: 'Explore Analytics',
  },
  {
    title: 'Enterprise Security',
    desc: 'Deny-by-default APIs, workspace isolation, anti-poaching phone/email masking, and immutable audit logs.',
    gradient: 'linear-gradient(135deg, #059669, #10B981)',
    accent: 'rgba(16, 185, 129, 0.35)',
    icon: ShieldCheck,
    href: '#faq',
    cta: 'Security Architecture',
  },
  {
    title: '360° AI Workflow & Characters',
    desc: 'Watch 12 unique AI agent characters collaborate across lead capture, qualification, billing, and retention.',
    gradient: 'linear-gradient(135deg, #D97706, #F59E0B)',
    accent: 'rgba(245, 158, 11, 0.35)',
    icon: Zap,
    href: '#workflow-360',
    cta: 'Watch 360° Flow',
  },
  {
    title: '16 Powerful Modules',
    desc: 'CRM, Omnichannel Inbox, QR Campaigns, Workflow Studio, Billing, and BI unified in one workspace.',
    gradient: 'linear-gradient(135deg, #7C3AED, #3B82F6)',
    accent: 'rgba(124, 58, 237, 0.35)',
    icon: Layers,
    href: '#modules',
    cta: 'Tour 16 Modules',
  },
  {
    title: 'Flat Tier Pricing',
    desc: 'Predictable workspace tiers with zero per-seat tax and human approval required before invoices are sent.',
    gradient: 'linear-gradient(135deg, #0891B2, #22D3EE)',
    accent: 'rgba(34, 211, 238, 0.35)',
    icon: CreditCard,
    href: '#pricing',
    cta: 'Compare Plans',
  },
];

const MODULES_16 = [
  { name: 'Command Centre', desc: 'Single-pane daily priorities, SLA alerts, and live workspace telemetry.' },
  { name: 'AI Autopilot', desc: 'Autonomous follow-ups, rotting-deal sweeps, and 2-hour human takeover.' },
  { name: 'Lead Discovery', desc: '4-stage B2B prospect finder with ICP scoring and verified observations.' },
  { name: 'Lead Intelligence', desc: 'Website X-Ray gap scanner and BANT qualification receipts.' },
  { name: 'Leads & Contacts', desc: 'Instant full-text search, anti-poaching PII masking, and 2-minute CSV bridge.' },
  { name: 'Companies', desc: 'Account hierarchy, multi-contact tracking, and linked deal history.' },
  { name: 'Sales Pipeline', desc: 'Sector-morphed stages with drag-free inline updates and rotting alerts.' },
  { name: 'Opportunities', desc: 'Opportunity Case lifecycle from baseline to verified revenue outcome.' },
  { name: 'Conversations', desc: 'Sub-2s omnichannel WhatsApp/Web concierge with catalog evidence receipts.' },
  { name: 'Campaigns & QR', desc: 'Instant QR pamphlet generator for print PDF and WhatsApp PNG.' },
  { name: 'Workflow Studio', desc: 'No-code visual automation graph with human approval checkpoints.' },
  { name: '12 AI Agents', desc: 'Specialized agents coordinated via least-privilege tool orchestration.' },
  { name: 'Tasks & Calendar', desc: 'Automated follow-up tasks, booking links, and SLA reminders.' },
  { name: 'Business Intelligence', desc: 'Read-only sqlglot OLAP queries and weighted revenue forecasting.' },
  { name: 'Analytics & Reports', desc: 'Boardroom PDF exports and Tally, QuickBooks & Xero ledgers.' },
  { name: 'Integrations & Settings', desc: 'HMAC webhooks, scoped API keys, SSO/OIDC, and brand configuration.' },
];

const CANONICAL_12_AGENTS = [
  { name: 'Morph', role: 'Image generation & editing (durable queue; separate exact text layer)' },
  { name: 'Scout', role: 'Lawful lead discovery & source-attributed research' },
  { name: 'Concierge', role: '24/7 multilingual inquiry qualification' },
  { name: 'Studio', role: 'QR pamphlet & layout composition' },
  { name: 'Command', role: 'Executive Command Centre & daily overview' },
  { name: 'Bridge', role: 'CSV migration & modular integrations' },
  { name: 'Aegis', role: 'Security, RBAC, consent & privacy shield' },
  { name: 'Ledger', role: 'Flat-tier billing, GST/VAT PDFs & approvals' },
  { name: 'Retain', role: 'Deal-decay monitoring & human takeover' },
  { name: 'Pulse', role: 'Revenue signals & simulation models' },
  { name: 'Sandbox', role: 'Isolated private QA & staging mode' },
  { name: 'Analyst', role: 'Guarded read-only analytics & reports' },
];

const FAQS = [
  {
    q: 'How does flat workspace pricing work?',
    a: 'Each Profibuis workspace plan includes a clear user allowance — Basic (up to 3), Growth (up to 8), Professional (up to 20), Business (up to 50), and Enterprise (custom) — with no hidden per-seat surprise charges.',
  },
  {
    q: 'Is Profibuis built on open-source, self-hostable technology?',
    a: 'Yes. The backend uses FastAPI, PostgreSQL 16 + pgvector, a durable PostgreSQL-backed job worker, and Caddy HTTPS with permissive Apache-2.0 / MIT open-weight AI candidates — zero mandatory paid AI APIs or proprietary lock-in.',
  },
  {
    q: 'Are invoices, messages, or high-impact actions sent automatically without review?',
    a: 'No. Profibuis enforces explicit human approval gates (PENDING_APPROVAL → APPROVED → SENT) before sensitive actions, external messages, or invoices are executed.',
  },
  {
    q: 'How are Customer Revenue Autopilot and the Internal Growth Engine separated?',
    a: 'They are strictly isolated. Customer Revenue Autopilot operates only inside a subscriber’s own tenant workspace, while the internal Profibuis Growth Engine never accesses private customer CRM data.',
  },
  {
    q: 'Do core CRM workflows still work if AI models are unavailable?',
    a: 'Yes. Contacts, companies, leads, pipelines, tasks, notes, and reporting are designed to run independently of AI inference. See /status for live deployment transparency.',
  },
];

export default function HomePage() {
  const [telemetry, setTelemetry] = useState<MetaTelemetry>({
    active_leads: 0,
    opportunity_cases: 0,
    xray_traces: 0,
    median_qualification_latency: '1.4s',
  });
  const [currency, setCurrency] = useState<'INR' | 'USD' | 'EUR' | 'GBP' | 'AED'>('INR');
  const [tiers, setTiers] = useState<PricingTier[]>(() => buildClientPricing('INR').tiers);
  const [activeModuleIdx, setActiveModuleIdx] = useState(0);
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  // Live Domain & Blueprint Creator state
  const [domainInput, setDomainInput] = useState('Automobile Dealership');
  const [blueprint, setBlueprint] = useState<BlueprintData>({
    sector_key: 'dealership',
    sector_label: 'Automobile Dealership',
    stages: ['WhatsApp Inquiry', 'Test Drive Booked', 'Quote Sent', 'Finance Approval', 'Delivered'],
    fields: ['Vehicle Model', 'Variant & Fuel', 'Preferred Test Drive Slot', 'Trade-In Vehicle', 'City'],
    bant_rules: {
      budget: 'On-road budget or EMI comfort confirmed',
      authority: 'Primary vehicle decision maker',
      need: 'Model & variant shortlisted',
      timeline: 'Purchase window within 30 days',
    },
    client_bot: {
      bot_name: 'Profibuis Concierge™',
      bot_role: 'Dealership Specialist',
      bot_greeting: 'Welcome! Tell me which model you are exploring and I can book your VIP test drive in 30 seconds.',
    },
  });
  const [domainImageSrc, setDomainImageSrc] = useState('/images/niche-dealership.jpg');
  const [morphing, setMorphing] = useState(false);

  const [selectedTier, setSelectedTier] = useState('Basic — ₹599/month');
  const [formName, setFormName] = useState('');
  const [formCompany, setFormCompany] = useState('');
  const [formRole, setFormRole] = useState('');
  const [formNote, setFormNote] = useState('');
  const [consentChecked, setConsentChecked] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitStatus, setSubmitStatus] = useState<{ ok: boolean; msg: string } | null>(null);

  useEffect(() => {
    apiFetch('/api/v1/meta')
      .then((res) => {
        if (res?.telemetry) {
          setTelemetry(res.telemetry);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    setTiers(buildClientPricing(currency).tiers);
    apiFetch(`/api/v1/billing/pricing?currency=${currency}`)
      .then((res) => {
        if (Array.isArray(res?.tiers) && res.tiers.length > 0) {
          setTiers(res.tiers);
        }
      })
      .catch(() => {});
  }, [currency]);

  const runLiveBlueprint = async (targetDomain: string) => {
    const query = targetDomain.trim() || 'Modern Business';
    setDomainInput(query);
    setMorphing(true);
    const imgUrl = `${getApiBase()}/api/v1/sector-morph/custom-image?business=${encodeURIComponent(query)}&t=${Date.now()}`;
    setDomainImageSrc(imgUrl);
    try {
      const res = await apiFetch<BlueprintData>('/api/v1/public/blueprint-preview', {
        method: 'POST',
        body: JSON.stringify({ business_input: query, apply_to_workspace: false }),
      });
      if (res?.sector_label) {
        setBlueprint(res);
      }
    } catch {
      // Keep current blueprint preview if backend is temporarily unreachable
    } finally {
      setMorphing(false);
    }
  };

  const handleSelectPlan = (tier: PricingTier) => {
    setSelectedTier(`${tier.code} — ${tier.name}`);
    const el = document.getElementById('demo-form');
    if (el) el.scrollIntoView({ behavior: 'smooth' });
  };

  const handlePilotSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!consentChecked) {
      setSubmitStatus({ ok: false, msg: 'Please confirm consent so we can contact you about your pilot.' });
      return;
    }
    setSubmitting(true);
    setSubmitStatus(null);
    try {
      const res = await apiFetch('/api/v1/pilot-requests', {
        method: 'POST',
        body: JSON.stringify({
          name: formName.trim(),
          company: formCompany.trim(),
          role: formRole.trim() || 'Founder / Lead',
          package_choice: selectedTier,
          workflow_note: formNote.trim() || 'Requested from Profibuis website',
        }),
      });
      setSubmitStatus({
        ok: true,
        msg: res?.message || 'Pilot request received. Our team will reach out shortly.',
      });
      setFormName('');
      setFormCompany('');
      setFormRole('');
      setFormNote('');
    } catch {
      setSubmitStatus({
        ok: false,
        msg: 'Our enquiry backend is being connected. Please email support@profibuis.com with your workspace requirements.',
      });
    } finally {
      setSubmitting(false);
    }
  };

  const activeModule = MODULES_16[activeModuleIdx];

  return (
    <div className="pf-page">
      <Navbar />

      <main>
        {/* HERO SECTION */}
        <section className="pf-hero">
          <div className="container">
            <div className="pf-hero-grid">
              <div className="fade-up">
                <div className="pf-eyebrow">
                  <Sparkles size={14} />
                  <span>The Future of Business, Powered by AI</span>
                </div>

                <h1 className="pf-hero-title">
                  <span className="grad-text">Profibuis</span>
                  <br />
                  The AI CRM That Moves Your Business Forward
                </h1>

                <p className="pf-hero-sub">
                  An intelligent, all-in-one platform that finds leads, adapts to any domain in 60 seconds, connects 12 AI agents in a 360° workflow, and grows your business — with human approval before invoices are sent.
                </p>

                <div className="pf-hero-checks">
                  <span className="pf-hero-check">
                    <CheckCircle2 size={15} color="#22D3EE" />
                    <span>16 Native Modules</span>
                  </span>
                  <span className="pf-hero-check">
                    <CheckCircle2 size={15} color="#A78BFA" />
                    <span>Live Blueprint &amp; Visuals</span>
                  </span>
                  <span className="pf-hero-check">
                    <CheckCircle2 size={15} color="#34D399" />
                    <span>Teri™ Humanoid AI</span>
                  </span>
                  <span className="pf-hero-check">
                    <CheckCircle2 size={15} color="#60A5FA" />
                    <span>Flat Tier Pricing</span>
                  </span>
                </div>

                <div className="pf-hero-ctas">
                  <a href="#blueprint" className="btn-grad">
                    <span>Create Live Blueprint</span>
                    <ArrowRight size={16} />
                  </a>
                  <Link href="/sandbox/" className="btn-glass">
                    <Play size={15} />
                    <span>Try Live Sandbox</span>
                  </Link>
                </div>

                <div className="pf-hero-facts">
                  <span>16 Integrated Modules</span>
                  <span>•</span>
                  <span>Zero Per-Seat Tax</span>
                  <span>•</span>
                  <span>Anti-Poaching DLP</span>
                  <span>•</span>
                  <span>DPDP &amp; GDPR Consent</span>
                </div>
              </div>

              {/* 3D-TILTED REAL DASHBOARD PREVIEW */}
              <div className="hero-3d-stage fade-up">
                <div className="hero-3d-frame" aria-label="Profibuis Live Workspace Preview">
                  <div className="dash-preview-shell">
                    <aside className="dash-preview-rail">
                      <div style={{ fontWeight: 700, fontSize: '0.78rem', marginBottom: 4, color: '#F8FAFC' }}>
                        Profibuis
                      </div>
                      <div className="dash-rail-item active">Command Centre</div>
                      <div className="dash-rail-item">Leads &amp; Contacts</div>
                      <div className="dash-rail-item">Sales Pipeline</div>
                      <div className="dash-rail-item">AI Autopilot</div>
                      <div className="dash-rail-item">Analytics &amp; BI</div>
                      <div className="dash-rail-item">Security &amp; 2FA</div>
                    </aside>

                    <div className="dash-preview-main">
                      <div className="dash-preview-top">
                        <div>
                          <div style={{ fontWeight: 700, fontSize: '0.86rem' }}>
                            Workspace Overview
                          </div>
                          <div style={{ fontSize: '0.7rem', color: '#A5ADCB' }}>
                            Live Workspace Telemetry • Human Approval Active
                          </div>
                        </div>
                        <span
                          style={{
                            fontSize: '0.68rem',
                            padding: '3px 9px',
                            borderRadius: 999,
                            background: 'rgba(34, 211, 238, 0.16)',
                            border: '1px solid rgba(34, 211, 238, 0.35)',
                            color: '#67E8F9',
                            fontWeight: 600,
                          }}
                        >
                          16 Modules Ready
                        </span>
                      </div>

                      <div className="dash-kpi-row">
                        <div className="dash-kpi-box">
                          <div className="dash-kpi-label">Active Leads</div>
                          <div className="dash-kpi-val">{telemetry.active_leads ?? 0}</div>
                        </div>
                        <div className="dash-kpi-box">
                          <div className="dash-kpi-label">Cases</div>
                          <div className="dash-kpi-val">{telemetry.opportunity_cases ?? 0}</div>
                        </div>
                        <div className="dash-kpi-box">
                          <div className="dash-kpi-label">X-Ray Traces</div>
                          <div className="dash-kpi-val">{telemetry.xray_traces ?? 0}</div>
                        </div>
                        <div className="dash-kpi-box">
                          <div className="dash-kpi-label">Reply Speed</div>
                          <div className="dash-kpi-val">{telemetry.median_qualification_latency ?? '1.4s'}</div>
                        </div>
                      </div>

                      <div className="dash-chart-row">
                        <div className="dash-panel">
                          <div style={{ fontSize: '0.72rem', fontWeight: 600, marginBottom: 6, color: '#CBD5E1' }}>
                            Pipeline Velocity
                          </div>
                          <svg viewBox="0 0 240 76" width="100%" height="70" aria-hidden="true">
                            <defs>
                              <linearGradient id="pfArea" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="0%" stopColor="#22D3EE" stopOpacity="0.45" />
                                <stop offset="100%" stopColor="#6D28D9" stopOpacity="0.02" />
                              </linearGradient>
                            </defs>
                            <path
                              d="M0 64 C35 58, 55 44, 85 48 C115 52, 135 28, 165 30 C195 32, 215 14, 240 10 L240 76 L0 76 Z"
                              fill="url(#pfArea)"
                            />
                            <path
                              d="M0 64 C35 58, 55 44, 85 48 C115 52, 135 28, 165 30 C195 32, 215 14, 240 10"
                              fill="none"
                              stroke="#22D3EE"
                              strokeWidth="2.5"
                            />
                          </svg>
                        </div>

                        <div className="dash-panel" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.72rem', fontWeight: 600 }}>
                            <Bot size={14} color="#A78BFA" />
                            <span>Teri™ AI Assistant</span>
                          </div>
                          <div style={{ fontSize: '0.7rem', color: '#A5ADCB', lineHeight: 1.45 }}>
                            &ldquo;Pending invoices stay locked until human approval. Click the Teri™ mascot below to chat live.&rdquo;
                          </div>
                          <Link
                            href="/dashboard/"
                            style={{ fontSize: '0.7rem', color: '#67E8F9', fontWeight: 600 }}
                          >
                            Open Workspace →
                          </Link>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* LIVE DOMAIN & BLUEPRINT CREATOR + CUSTOM DOMAIN VISUALS */}
        <section id="blueprint" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <div className="pf-eyebrow" style={{ marginBottom: 12 }}>
                <Wand2 size={14} />
                <span>Live Domain Morph &amp; Blueprint Creator</span>
              </div>
              <h2 className="pf-section-title">Explore Any Domain. Watch Profibuis Morph Live.</h2>
              <p className="pf-section-sub">
                Type any industry or click a domain below — Profibuis generates your custom pipeline stages, fields, BANT rules, AI concierge, and bespoke domain visual in real time.
              </p>
            </div>

            <div className="glass-card" style={{ padding: '24px', marginBottom: 20 }}>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  runLiveBlueprint(domainInput);
                }}
                style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 16 }}
              >
                <input
                  type="text"
                  value={domainInput}
                  onChange={(e) => setDomainInput(e.target.value)}
                  placeholder="Enter any business domain (e.g. Solar EPC, Dental Clinic, Wedding Studio)..."
                  aria-label="Business domain input"
                  style={{
                    flex: '1 1 280px',
                    padding: '12px 16px',
                    borderRadius: 999,
                    border: '1px solid var(--glass-border)',
                    background: 'var(--bg-subtle)',
                    color: 'var(--ink-primary)',
                    fontSize: '0.95rem',
                  }}
                />
                <button type="submit" disabled={morphing} className="btn-grad">
                  <Sparkles size={15} />
                  <span>{morphing ? 'Morphing Blueprint...' : 'Generate Blueprint & Visual'}</span>
                </button>
              </form>

              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 22 }}>
                {DOMAIN_QUICK_PICKS.map((d) => (
                  <button
                    key={d}
                    type="button"
                    onClick={() => runLiveBlueprint(d)}
                    className={`module-pill ${blueprint.sector_label === d ? 'active' : ''}`}
                  >
                    {d}
                  </button>
                ))}
              </div>

              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
                  gap: 20,
                  alignItems: 'stretch',
                }}
              >
                <div
                  style={{
                    borderRadius: 14,
                    overflow: 'hidden',
                    border: '1px solid var(--glass-border)',
                    background: 'var(--bg-subtle)',
                    display: 'flex',
                    flexDirection: 'column',
                  }}
                >
                  <img
                    src={domainImageSrc}
                    alt={`${blueprint.sector_label} bespoke visual`}
                    style={{ width: '100%', height: 220, objectFit: 'cover', display: 'block' }}
                  />
                  <div style={{ padding: '14px 16px' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--cyan)', marginBottom: 4 }}>
                      CUSTOM DOMAIN VISUAL • {blueprint.sector_label.toUpperCase()}
                    </div>
                    <div style={{ fontSize: '0.9rem', color: 'var(--ink-secondary)' }}>
                      {blueprint.client_bot?.bot_name || 'Profibuis Concierge™'}: &ldquo;{blueprint.client_bot?.bot_greeting || 'Ready to qualify inbound leads automatically.'}&rdquo;
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: 14, justifyContent: 'space-between' }}>
                  <div>
                    <div style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--cyan)', marginBottom: 8 }}>
                      GENERATED PIPELINE STAGES ({blueprint.stages.length})
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                      {blueprint.stages.map((st, i) => (
                        <span
                          key={st}
                          style={{
                            padding: '6px 12px',
                            borderRadius: 999,
                            background: 'rgba(109, 40, 217, 0.22)',
                            border: '1px solid rgba(167, 139, 250, 0.35)',
                            fontSize: '0.82rem',
                            fontWeight: 600,
                          }}
                        >
                          {i + 1}. {st}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div>
                    <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#A78BFA', marginBottom: 8 }}>
                      CUSTOM CRM FIELDS ({blueprint.fields.length})
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                      {blueprint.fields.map((fld) => (
                        <span
                          key={fld}
                          style={{
                            padding: '5px 11px',
                            borderRadius: 10,
                            background: 'var(--bg-subtle)',
                            border: '1px solid var(--glass-border)',
                            fontSize: '0.8rem',
                            color: 'var(--ink-secondary)',
                          }}
                        >
                          {fld}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
                    <Link href="/onboarding/" className="btn-grad btn-sm">
                      <span>Apply in 60s Onboarding</span>
                      <ArrowRight size={14} />
                    </Link>
                    <Link href="/sandbox/" className="btn-glass btn-sm">
                      <span>Open Full CRM Sandbox</span>
                    </Link>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 360-DEGREE PROFIBUIS CONNECT AI WORKFLOW */}
        <section id="workflow-360" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <h2 className="pf-section-title">360° Profibuis Connect AI Workflow</h2>
              <p className="pf-section-sub">
                Watch how our 12 unique AI characters hand off leads, verify pricing receipts, enforce anti-poaching security, and close revenue loops automatically.
              </p>
            </div>
            <LiveAgentChoreography />
          </div>
        </section>

        {/* 12 UNIQUE AI CHARACTERS & INTERACTIVE EXPLORER */}
        <section id="ai-characters" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <h2 className="pf-section-title">12 Autonomous AI Characters You Can Test Live</h2>
              <p className="pf-section-sub">
                Click any character to inspect its role, security guardrails, and live capabilities.
              </p>
            </div>
            <AgentConstellation />
          </div>
        </section>

        {/* 6 COLOUR-CODED FEATURE CARDS */}
        <section id="features" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <h2 className="pf-section-title">Everything You Need to Scale Your Business</h2>
              <p className="pf-section-sub">
                16 native modules, 12 autonomous AI agents, and flat workspace pricing — built on one fast, zero-trust platform.
              </p>
            </div>

            <div className="feature-bento-grid">
              {FEATURE_CARDS.map((card) => {
                const Icon = card.icon;
                return (
                  <div
                    key={card.title}
                    className="glass-card feature-bento-card"
                    style={{ borderColor: card.accent }}
                  >
                    <div>
                      <div className="feature-icon-pill" style={{ background: card.gradient, marginBottom: 14 }}>
                        <Icon size={20} />
                      </div>
                      <h3 style={{ fontSize: '1.15rem', marginBottom: 8 }}>{card.title}</h3>
                      <p style={{ fontSize: '0.92rem', color: 'var(--ink-muted)', marginBottom: 0 }}>
                        {card.desc}
                      </p>
                    </div>
                    <Link
                      href={card.href}
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: 6,
                        fontSize: '0.86rem',
                        fontWeight: 700,
                        color: 'var(--cyan)',
                      }}
                    >
                      <span>{card.cta}</span>
                      <ArrowRight size={14} />
                    </Link>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* INTERACTIVE 16-MODULE TOUR */}
        <section id="modules" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <h2 className="pf-section-title">Interactive 16-Module Workspace Tour</h2>
              <p className="pf-section-sub">
                Every module works out of the box on the same domain — no Marketplace add-on paywalls.
              </p>
            </div>

            <div className="module-pill-grid" role="tablist" aria-label="16 Profibuis Modules">
              {MODULES_16.map((mod, idx) => (
                <button
                  key={mod.name}
                  type="button"
                  role="tab"
                  aria-selected={idx === activeModuleIdx}
                  className={`module-pill ${idx === activeModuleIdx ? 'active' : ''}`}
                  onClick={() => setActiveModuleIdx(idx)}
                >
                  {mod.name}
                </button>
              ))}
            </div>

            <div
              className="glass-card"
              style={{
                maxWidth: 780,
                margin: '0 auto',
                padding: '24px 28px',
                display: 'flex',
                flexWrap: 'wrap',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: 16,
              }}
            >
              <div style={{ flex: '1 1 420px' }}>
                <div style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--cyan)', marginBottom: 4 }}>
                  MODULE {activeModuleIdx + 1} OF 16
                </div>
                <h3 style={{ fontSize: '1.28rem', marginBottom: 6 }}>{activeModule.name}</h3>
                <p style={{ margin: 0, color: 'var(--ink-muted)', fontSize: '0.95rem' }}>
                  {activeModule.desc}
                </p>
              </div>
              <Link href="/sandbox/" className="btn-glass">
                <span>Try in Sandbox</span>
                <ArrowRight size={15} />
              </Link>
            </div>
          </div>
        </section>

        {/* OPEN-SOURCE ZERO-SUBSCRIPTION ARCHITECTURE SECTION */}
        <section id="open-source" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <div className="eyebrow" style={{ marginBottom: 10 }}>Open-Source &bull; Self-Hostable &bull; Zero Paid AI Lock-In</div>
              <h2 className="pf-section-title">One Modular CRM &amp; 12-Agent Workforce You Own</h2>
              <p className="pf-section-sub">
                Built around FastAPI, PostgreSQL 16 + pgvector, a durable job worker, Caddy HTTPS, and permissively
                licensed open-weight AI candidates (Apache-2.0 / MIT). Core CRM stays usable even when AI models are offline.
              </p>
            </div>

            <div className="grid-2" style={{ marginBottom: 24 }}>
              <div className="glass-card" style={{ padding: 24 }}>
                <h3 style={{ fontSize: '1.12rem', marginBottom: 8 }}>Customer Revenue Autopilot</h3>
                <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--ink-secondary)', lineHeight: 1.6 }}>
                  Runs exclusively inside each customer’s isolated workspace to discover opportunities, qualify leads,
                  manage follow-ups, track relationships, and surface verifiable outcomes with human approval gates.
                </p>
              </div>
              <div className="glass-card" style={{ padding: 24 }}>
                <h3 style={{ fontSize: '1.12rem', marginBottom: 8 }}>Internal Profibuis Growth Engine</h3>
                <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--ink-secondary)', lineHeight: 1.6 }}>
                  Strictly separated database permissions, credentials, memory, and workflows solely for Profibuis’s
                  own enquiries, onboarding, and retention — never accesses private customer CRM records.
                </p>
              </div>
            </div>

            <div className="glass-card" style={{ padding: 24, marginBottom: 20 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap', marginBottom: 14 }}>
                <h3 style={{ fontSize: '1.1rem', margin: 0 }}>The 12 Canonical Profibuis Agents</h3>
                <Link href="/status" className="btn-glass" style={{ padding: '7px 14px', fontSize: '0.82rem' }}>
                  <span>View Live Status &amp; Transparency</span>
                  <ArrowRight size={14} />
                </Link>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 10 }}>
                {CANONICAL_12_AGENTS.map((agent) => (
                  <div
                    key={agent.name}
                    style={{
                      padding: '10px 12px',
                      borderRadius: 12,
                      border: '1px solid var(--glass-border)',
                      background: 'rgba(255,255,255,0.03)',
                    }}
                  >
                    <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--ink-primary)' }}>{agent.name}</div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--ink-muted)', marginTop: 2 }}>{agent.role}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* PRICING SECTION */}
        <section id="pricing" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <h2 className="pf-section-title">Transparent Monthly Workspace Pricing</h2>
              <p className="pf-section-sub">
                Flat workspace tiers with no hidden per-seat surprise fees. No free-forever plan or public free demo —
                choose the plan that matches your team size:
              </p>

              <div style={{ display: 'inline-flex', gap: 8, marginTop: 14, flexWrap: 'wrap', justifyContent: 'center' }}>
                {(['INR', 'USD', 'EUR', 'GBP', 'AED'] as const).map((cur) => (
                  <button
                    key={cur}
                    type="button"
                    onClick={() => setCurrency(cur)}
                    className={`module-pill ${currency === cur ? 'active' : ''}`}
                  >
                    {cur}
                  </button>
                ))}
              </div>
            </div>

            <div className="pricing-grid">
              {tiers.map((tier) => {
                const isFeatured = tier.id === 'tier_professional';
                const isCustom = tier.id === 'tier_enterprise' || (tier.price ?? tier.amount ?? 0) === 0;
                return (
                  <div
                    key={tier.id}
                    className={`glass-card pricing-card ${isFeatured ? 'featured' : ''}`}
                  >
                    <div>
                      <div style={{ fontSize: '0.76rem', fontWeight: 700, color: 'var(--cyan)', marginBottom: 4 }}>
                        {tier.badge}
                      </div>
                      <h3 style={{ fontSize: '1.08rem', marginBottom: 8 }}>{tier.name}</h3>
                      <div
                        style={{
                          fontFamily: 'var(--font-display)',
                          fontWeight: 800,
                          fontSize: '1.65rem',
                          marginBottom: 4,
                        }}
                      >
                        {isCustom ? 'Custom' : `${formatMoney(tier.price ?? tier.amount ?? 0, currency)}/mo`}
                      </div>
                      <div style={{ fontSize: '0.78rem', color: 'var(--ink-muted)', marginBottom: 14 }}>
                        {isCustom ? 'Custom terms & users' : `Up to ${tier.max_users} users`}
                      </div>

                      <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'flex', flexDirection: 'column', gap: 8 }}>
                        {tier.highlights.map((h) => (
                          <li key={h} style={{ display: 'flex', gap: 8, fontSize: '0.84rem', color: 'var(--ink-secondary)' }}>
                            <Check size={15} color="#22D3EE" style={{ flexShrink: 0, marginTop: 3 }} />
                            <span>{h}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    <button
                      type="button"
                      onClick={() => handleSelectPlan(tier)}
                      className={isFeatured ? 'btn-grad btn-full' : 'btn-glass btn-full'}
                    >
                      <span>{isCustom ? 'Contact Sales' : `Select ${tier.name}`}</span>
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* FAQ SECTION */}
        <section id="faq" className="pf-section">
          <div className="container">
            <div className="pf-section-head">
              <h2 className="pf-section-title">Frequently Asked Questions</h2>
              <p className="pf-section-sub">
                Clear answers on pricing, security, human approval, and onboarding.
              </p>
            </div>

            <div className="faq-list">
              {FAQS.map((item, idx) => {
                const isOpen = openFaq === idx;
                return (
                  <div key={item.q} className="glass-card faq-item">
                    <button
                      type="button"
                      className="faq-q"
                      aria-expanded={isOpen}
                      onClick={() => setOpenFaq(isOpen ? null : idx)}
                    >
                      <span>{item.q}</span>
                      <ChevronDown
                        size={18}
                        style={{
                          transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)',
                          transition: 'transform 0.2s ease',
                          flexShrink: 0,
                        }}
                      />
                    </button>
                    {isOpen && (
                      <p style={{ marginTop: 12, marginBottom: 0, fontSize: '0.94rem', color: 'var(--ink-muted)' }}>
                        {item.a}
                      </p>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* PILOT / DEMO FORM */}
        <section id="demo-form" className="pf-section">
          <div className="container">
            <div
              className="glass-card"
              style={{
                maxWidth: 720,
                margin: '0 auto',
                padding: '32px 28px',
                borderColor: 'rgba(34, 211, 238, 0.3)',
              }}
            >
              <div style={{ textAlign: 'center', marginBottom: 22 }}>
                <h2 style={{ fontSize: '1.65rem', marginBottom: 8 }}>Request Workspace Access</h2>
                <p style={{ color: 'var(--ink-muted)', margin: 0 }}>
                  Selected plan: <strong style={{ color: 'var(--ink-primary)' }}>{selectedTier}</strong>
                </p>
              </div>

              <form onSubmit={handlePilotSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 12 }}>
                  <input
                    required
                    type="text"
                    placeholder="Your Full Name *"
                    value={formName}
                    onChange={(e) => setFormName(e.target.value)}
                    style={{
                      padding: '12px 14px',
                      borderRadius: 12,
                      border: '1px solid var(--glass-border)',
                      background: 'var(--bg-subtle)',
                      color: 'var(--ink-primary)',
                    }}
                  />
                  <input
                    required
                    type="text"
                    placeholder="Company / Business Name *"
                    value={formCompany}
                    onChange={(e) => setFormCompany(e.target.value)}
                    style={{
                      padding: '12px 14px',
                      borderRadius: 12,
                      border: '1px solid var(--glass-border)',
                      background: 'var(--bg-subtle)',
                      color: 'var(--ink-primary)',
                    }}
                  />
                </div>

                <input
                  type="text"
                  placeholder="Your Role (e.g. Founder, Sales Head)"
                  value={formRole}
                  onChange={(e) => setFormRole(e.target.value)}
                  style={{
                    padding: '12px 14px',
                    borderRadius: 12,
                    border: '1px solid var(--glass-border)',
                    background: 'var(--bg-subtle)',
                    color: 'var(--ink-primary)',
                  }}
                />

                <textarea
                  rows={3}
                  placeholder="What workflow or CRM bottleneck do you want Profibuis to solve first?"
                  value={formNote}
                  onChange={(e) => setFormNote(e.target.value)}
                  style={{
                    padding: '12px 14px',
                    borderRadius: 12,
                    border: '1px solid var(--glass-border)',
                    background: 'var(--bg-subtle)',
                    color: 'var(--ink-primary)',
                    resize: 'vertical',
                  }}
                />

                <label style={{ display: 'flex', alignItems: 'flex-start', gap: 10, fontSize: '0.84rem', color: 'var(--ink-muted)', cursor: 'pointer' }}>
                  <input
                    type="checkbox"
                    checked={consentChecked}
                    onChange={(e) => setConsentChecked(e.target.checked)}
                    style={{ marginTop: 3 }}
                  />
                  <span>
                    I consent to Profibuis storing this enquiry to respond about workspace plans and onboarding (DPDP / GDPR compliant).
                  </span>
                </label>

                {submitStatus && (
                  <div
                    role="status"
                    style={{
                      padding: '10px 14px',
                      borderRadius: 12,
                      fontSize: '0.88rem',
                      background: submitStatus.ok ? 'rgba(16, 185, 129, 0.16)' : 'rgba(225, 29, 72, 0.16)',
                      border: `1px solid ${submitStatus.ok ? 'rgba(16, 185, 129, 0.4)' : 'rgba(225, 29, 72, 0.4)'}`,
                      color: 'var(--ink-primary)',
                    }}
                  >
                    {submitStatus.msg}
                  </div>
                )}

                <button type="submit" disabled={submitting} className="btn-grad btn-full">
                  <span>{submitting ? 'Submitting...' : 'Submit Workspace Enquiry'}</span>
                  <ArrowRight size={16} />
                </button>
              </form>
            </div>
          </div>
        </section>

        {/* TRUST STRIP */}
        <section style={{ padding: '12px 0 24px' }}>
          <div className="container">
            <div className="trust-strip">
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                <Lock size={15} color="#22D3EE" />
                <span>Deny-by-Default Server Permissions</span>
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                <ShieldCheck size={15} color="#34D399" />
                <span>Human Approval Before Invoices Are Sent</span>
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                <Layers size={15} color="#A78BFA" />
                <span>16 Native Modules • Zero Seat Tax</span>
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                <Sparkles size={15} color="#F59E0B" />
                <span>Built for Speed on Next.js + Real-Time Analytics</span>
              </span>
            </div>
          </div>
        </section>
      </main>

      {/* FOOTER */}
      <footer className="site-footer">
        <div className="container">
          <div className="footer-grid">
            <div>
              <div className="nav-brand" style={{ marginBottom: 10 }}>
                <span className="nav-brand-badge">P.</span>
                <span className="nav-brand-name">Profibuis</span>
              </div>
              <p style={{ margin: 0, maxWidth: 280, fontSize: '0.86rem', color: 'var(--ink-muted)' }}>
                Profibuis: the AI CRM that moves your business forward.
              </p>
            </div>

            <div>
              <div style={{ fontWeight: 700, color: 'var(--ink-primary)', marginBottom: 10 }}>Product</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <Link href="/#blueprint">Blueprint Creator</Link>
                <Link href="/#workflow-360">360° AI Workflow</Link>
                <Link href="/#modules">16 Modules</Link>
                <Link href="/#pricing">Pricing</Link>
              </div>
            </div>

            <div>
              <div style={{ fontWeight: 700, color: 'var(--ink-primary)', marginBottom: 10 }}>Workspace</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <Link href="/dashboard/">Client Dashboard</Link>
                <Link href="/onboarding/">60s Onboarding</Link>
                <Link href="/sandbox/">Live Sandbox</Link>
                <Link href="/agents/">12 AI Agents</Link>
              </div>
            </div>

            <div>
              <div style={{ fontWeight: 700, color: 'var(--ink-primary)', marginBottom: 10 }}>Trust &amp; Legal</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <Link href="/terms">Terms of Service</Link>
                <Link href="/privacy">Privacy Policy</Link>
                <Link href="/refunds">Refund &amp; Cancellation</Link>
                <Link href="/status">System Status</Link>
                <Link href="/#faq">Security &amp; FAQ</Link>
                <Link href="/about">About Founders</Link>
                <Link href="/#demo-form">Request Access</Link>
              </div>
            </div>
          </div>

          <div
            style={{
              paddingTop: 18,
              borderTop: '1px solid var(--glass-border)',
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'space-between',
              gap: 12,
              fontSize: '0.82rem',
            }}
          >
            <span>© {new Date().getFullYear()} Profibuis. All rights reserved.</span>
            <span>Founded by Ashwin G &amp; Karthick V</span>
          </div>
        </div>
      </footer>

      {/* TERI HUMANOID AGENTIC AI ASSISTANT */}
      <ProfibuisTeri mode="public" />
    </div>
  );
}
