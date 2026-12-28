'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  Globe2,
  Lock,
  MessageSquare,
  Plus,
  QrCode,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-react';
import { apiFetch, getApiBase } from '@/lib/api';
import { useBrand } from '@/components/BrandMark';

const QUICK_SECTORS = [
  'Automobile Dealership',
  'Multi-Specialty Clinic',
  'Real Estate Brokerage',
  'Discrete Manufacturing',
  'Coaching Institute',
  'Artisan Bakery & Custom Cakes',
  'Solar Rooftop EPC',
  'Logistics Fleet Dispatch',
];

const LANG_LABELS: Record<string, string> = {
  en: 'English',
  ta: 'Tamil (தமிழ்)',
  hi: 'Hindi (हिन्दी)',
  ml: 'Malayalam (മലയാളം)',
  te: 'Telugu (తెలుగు)',
  kn: 'Kannada (ಕನ್ನಡ)',
  ar: 'Arabic (العربية)',
  es: 'Spanish',
  fr: 'French',
  de: 'German',
};

export interface SectorOnboardingBotProps {
  mode?: 'fullscreen' | 'embedded';
  onConfirmed?: (config: any) => void;
}

export function SectorOnboardingBot({ mode = 'fullscreen', onConfirmed }: SectorOnboardingBotProps) {
  const router = useRouter();
  const brand = useBrand();
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [businessInput, setBusinessInput] = useState('Automobile Dealership');
  const [avgTicket, setAvgTicket] = useState('₹45,000 / $850');
  const [leadChannels, setLeadChannels] = useState('WhatsApp, Web Forms, QR Walk-Ins');
  const [qualificationCriteria, setQualificationCriteria] = useState('Verified Budget + Preferred Slot + Decision Maker');
  const [blueprint, setBlueprint] = useState<any>({
    sector_label: 'Automobile Dealership',
    stages: ['WhatsApp Inquiry', 'Qualified Lead', 'Test Drive Booked', 'Quote Sent', 'Closed Won'],
    fields: ['Vehicle Model', 'Preferred Slot', 'Budget Range', 'Trade-In Status'],
    client_bot: {
      bot_name: 'Dealership Sales Concierge',
      bot_role: '24/7 Inquiry & Slot Reservation Specialist',
      greeting: 'Welcome! Tell me which model and preferred day works best for you.',
      qualifying_questions: ['Which model are you exploring?', 'Preferred showroom slot?'],
    },
    terminology: { deal: 'Vehicle Reservation', lead: 'Showroom Inquiry' },
    scripts_10_languages: {
      en: 'Hi! Confirmed slot availability & verified pricing for your inquiry. Reply with your preferred day to book.',
    },
  });
  const [clarifyingQuestions, setClarifyingQuestions] = useState<string[]>([]);
  const [botMessage, setBotMessage] = useState(
    'Tell me about your company—what industry are you in, what do you sell, and who is your ideal buyer? Watch the live 3D workspace assemble on the right.'
  );
  const [selectedLang, setSelectedLang] = useState('en');
  const [newStage, setNewStage] = useState('');
  const [newField, setNewField] = useState('');
  const [loading, setLoading] = useState(false);
  const [locking, setLocking] = useState(false);
  const [lockedSuccess, setLockedSuccess] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    apiFetch('/api/v1/sector-morph', {
      method: 'POST',
      body: JSON.stringify({ business_input: 'Automobile Dealership', apply_to_workspace: false }),
    })
      .then((res) => {
        if (res?.stages?.length) setBlueprint(res);
      })
      .catch(() => {});
  }, []);

  async function runDiscovery(customInput?: string, advanceStep = true) {
    const query = (customInput ?? businessInput).trim();
    if (!query) {
      setErrorMsg('Please describe your business or select an industry chip.');
      return;
    }
    setErrorMsg('');
    setLoading(true);
    try {
      const res = await apiFetch('/api/v1/onboarding/discover', {
        method: 'POST',
        body: JSON.stringify({
          business_input: query,
          avg_ticket: avgTicket,
          lead_channels: leadChannels,
          qualification_criteria: qualificationCriteria,
        }),
      });
      setBlueprint(res.blueprint);
      setClarifyingQuestions(res.clarifying_questions || []);
      setBotMessage(res.bot_message);
      if (advanceStep) {
        setStep(step === 1 ? 2 : 3);
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Discovery check failed.');
    } finally {
      setLoading(false);
    }
  }

  async function generateBlueprintFromStep2() {
    setLoading(true);
    try {
      const res = await apiFetch('/api/v1/onboarding/discover', {
        method: 'POST',
        body: JSON.stringify({
          business_input: businessInput || blueprint?.sector_label || 'Growth Business',
          avg_ticket: avgTicket,
          lead_channels: leadChannels,
          qualification_criteria: qualificationCriteria,
        }),
      });
      setBlueprint(res.blueprint);
      setBotMessage(res.bot_message);
      setStep(3);
    } finally {
      setLoading(false);
    }
  }

  async function confirmAndLockSector() {
    if (!blueprint) return;
    setLocking(true);
    setErrorMsg('');
    try {
      const res = await apiFetch('/api/v1/onboarding/confirm', {
        method: 'POST',
        body: JSON.stringify({
          sector_label: blueprint.sector_label,
          stages: blueprint.stages,
          fields: blueprint.fields,
          bot_name: blueprint.client_bot?.bot_name || `${blueprint.sector_label} Concierge`,
          bot_role: blueprint.client_bot?.bot_role || 'Autonomous Client Specialist',
          bot_greeting: blueprint.client_bot?.greeting || '',
          qualifying_questions: blueprint.client_bot?.qualifying_questions || [],
          deal_term: blueprint.terminology?.deal || 'Booking / Order',
          lead_term: blueprint.terminology?.lead || 'Inquiry',
        }),
      });
      setLockedSuccess(true);
      onConfirmed?.(res.sector_config);
      if (mode === 'fullscreen') {
        router.push('/dashboard');
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Could not lock configuration.');
    } finally {
      setLocking(false);
    }
  }

  const liveSectorTitle = (businessInput.trim() || blueprint?.sector_label || 'Custom Business').slice(0, 48);
  const liveStages: string[] = blueprint?.stages || [];
  const liveFields: string[] = blueprint?.fields || [];
  const liveScript =
    blueprint?.scripts_10_languages?.[selectedLang] ||
    blueprint?.scripts_10_languages?.en ||
    `Welcome to ${liveSectorTitle}! Share your requirement for an instant verified quote & slot reservation.`;

  return (
    <div className="spatial-stage" style={{ padding: mode === 'fullscreen' ? 28 : 22 }}>
      {/* Top 3-Step Visual Stepper */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 22 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div className="brand-mark">
            <Sparkles size={18} />
          </div>
          <div>
            <div className="eyebrow" style={{ marginBottom: 2 }}>
              {brand.name} Split-Screen Blueprint Studio
            </div>
            <h2 style={{ fontSize: mode === 'fullscreen' ? 21 : 18, margin: 0 }}>
              Sector Architect &amp; Live OS Preview
            </h2>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {[
            [1, '1. Domain Discovery'],
            [2, '2. Workflow Setup'],
            [3, '3. Blueprint & Lock'],
          ].map(([num, label]) => (
            <button
              key={num}
              type="button"
              className={`pill ${step === num ? 'pill-indigo' : Number(num) < step ? 'pill-emerald' : 'pill-sky'}`}
              style={{ border: 'none', cursor: 'pointer' }}
              onClick={() => setStep(num as 1 | 2 | 3)}
            >
              <span className="pill-dot" /> {label}
            </button>
          ))}
        </div>
      </div>

      {/* SPLIT-SCREEN LIVE STUDIO */}
      <div className="split-blueprint">
        {/* LEFT PANE: Conversational Questions & Editable Controls */}
        <div className="card" style={{ display: 'grid', gap: 16 }}>
          <div className="evidence-box" style={{ display: 'flex', gap: 10, alignItems: 'flex-start', borderLeftColor: 'var(--indigo)' }}>
            <Bot size={18} color="var(--indigo)" style={{ flexShrink: 0, marginTop: 2 }} />
            <div>
              <strong style={{ color: 'var(--ink-primary)' }}>Sector Architect:</strong> <span>{botMessage}</span>
            </div>
          </div>

          {errorMsg && <div className="pill pill-rose">{errorMsg}</div>}

          {step === 1 && (
            <div style={{ display: 'grid', gap: 14 }}>
              <label style={{ display: 'block', fontSize: 13, fontWeight: 600 }}>
                Select an Industry or Describe Your Exact Company:
              </label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 7 }}>
                {QUICK_SECTORS.map((sec) => (
                  <button
                    key={sec}
                    type="button"
                    className={`btn btn-sm ${businessInput === sec ? 'btn-primary' : 'btn-secondary'}`}
                    onClick={() => {
                      setBusinessInput(sec);
                      runDiscovery(sec, false);
                    }}
                  >
                    {sec}
                  </button>
                ))}
              </div>
              <input
                aria-label="Describe your business industry, products, and ideal customer"
                className="input"
                placeholder="e.g., Multi-specialty dental clinic serving families..."
                value={businessInput}
                onChange={(e) => setBusinessInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') runDiscovery();
                }}
              />
              <button type="button" className="btn btn-primary" onClick={() => runDiscovery(undefined, true)} disabled={loading}>
                <Zap size={15} /> {loading ? 'Assembling Blueprint...' : 'Continue to Workflow Questions'}
              </button>
            </div>
          )}

          {step === 2 && (
            <div style={{ display: 'grid', gap: 12 }}>
              <div>
                <label style={{ display: 'block', fontSize: 12.5, fontWeight: 600, marginBottom: 5 }}>
                  {clarifyingQuestions[0] || 'Average Deal / Ticket Size'}
                </label>
                <input className="input" value={avgTicket} onChange={(e) => setAvgTicket(e.target.value)} />
              </div>
              <div>
                <label style={{ display: 'block', fontSize: 12.5, fontWeight: 600, marginBottom: 5 }}>
                  {clarifyingQuestions[1] || 'Primary Buyer Channels'}
                </label>
                <input className="input" value={leadChannels} onChange={(e) => setLeadChannels(e.target.value)} />
              </div>
              <div>
                <label style={{ display: 'block', fontSize: 12.5, fontWeight: 600, marginBottom: 5 }}>
                  {clarifyingQuestions[2] || 'Qualification Rules'}
                </label>
                <input className="input" value={qualificationCriteria} onChange={(e) => setQualificationCriteria(e.target.value)} />
              </div>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 4 }}>
                <button type="button" className="btn btn-secondary btn-sm" onClick={() => setStep(1)}>
                  Back
                </button>
                <button type="button" className="btn btn-primary btn-sm" onClick={generateBlueprintFromStep2} disabled={loading}>
                  {loading ? 'Updating...' : 'Review & Lock Blueprint'} <ArrowRight size={14} />
                </button>
              </div>
            </div>
          )}

          {step === 3 && (
            <div style={{ display: 'grid', gap: 14 }}>
              <div>
                <div className="eyebrow">Customize Stages &amp; Custom Fields</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: 8 }}>
                  {liveStages.map((s) => (
                    <span key={s} className="pill pill-indigo">{s}</span>
                  ))}
                </div>
                <div style={{ display: 'flex', gap: 8 }}>
                  <input className="input" placeholder="Add pipeline stage..." value={newStage} onChange={(e) => setNewStage(e.target.value)} />
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => {
                      if (!newStage.trim()) return;
                      setBlueprint({ ...blueprint, stages: [...liveStages, newStage.trim()] });
                      setNewStage('');
                    }}
                  >
                    <Plus size={13} /> Stage
                  </button>
                </div>
              </div>

              <div>
                <div style={{ display: 'flex', gap: 8 }}>
                  <input className="input" placeholder="Add tracked field..." value={newField} onChange={(e) => setNewField(e.target.value)} />
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => {
                      if (!newField.trim()) return;
                      setBlueprint({ ...blueprint, fields: [...liveFields, newField.trim()] });
                      setNewField('');
                    }}
                  >
                    <Plus size={13} /> Field
                  </button>
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10, paddingTop: 10, borderTop: '1px solid var(--border-hairline)' }}>
                <div style={{ fontSize: 12, color: 'var(--ink-secondary)' }}>
                  <ShieldCheck size={14} color="var(--emerald)" style={{ verticalAlign: 'middle', marginRight: 5 }} />
                  Confirm to lock into 16-module OS.
                </div>
                <div style={{ display: 'flex', gap: 8 }}>
                  <button type="button" className="btn btn-secondary btn-sm" onClick={() => setStep(2)}>Back</button>
                  <button type="button" className="btn btn-primary" onClick={confirmAndLockSector} disabled={locking}>
                    <Lock size={14} /> {locking ? 'Locking...' : lockedSuccess ? 'Sector Locked!' : 'Confirm & Launch OS'}
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* RIGHT PANE: LIVE 3D-LAYERED ASSEMBLING PREVIEW */}
        <div className="dot-canvas" style={{ borderRadius: 16, border: '1px solid var(--glass-border)', padding: 18, display: 'grid', gap: 14 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
            <span className="pill pill-emerald">Live 3D Preview &bull; Assembling</span>
            <span className="mono" style={{ fontSize: 11.5, color: 'var(--indigo)', fontWeight: 700 }}>{liveSectorTitle}</span>
          </div>

          {/* Layer 1: Live Morphed Kanban Pipeline */}
          <div className="card card-sm" style={{ transform: 'perspective(900px) rotateX(1deg)', boxShadow: 'var(--shadow-ambient)' }}>
            <div style={{ fontSize: 11, fontWeight: 700, textTransform: 'uppercase', color: 'var(--ink-muted)', marginBottom: 8 }}>
              Layer 1 &bull; Custom Revenue Stages &amp; Tracked Fields
            </div>
            <div className="stage-stepper" style={{ marginBottom: 10 }}>
              {liveStages.map((st, idx) => (
                <div key={st} className={`stage-step-btn ${idx === 1 ? 'current' : idx === 0 ? 'done' : ''}`} style={{ cursor: 'default' }}>
                  {idx + 1}. {st}
                </div>
              ))}
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
              {liveFields.slice(0, 5).map((f) => (
                <span key={f} className="pill pill-sky" style={{ fontSize: 11 }}>{f}</span>
              ))}
            </div>
          </div>

          {/* Layer 2: Live WhatsApp Concierge Chat */}
          <div className="card card-sm">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
              <span style={{ fontSize: 11, fontWeight: 700, textTransform: 'uppercase', color: 'var(--ink-muted)' }}>
                <MessageSquare size={12} style={{ verticalAlign: 'middle', marginRight: 4 }} />
                Layer 2 &bull; {blueprint?.client_bot?.bot_name || `${liveSectorTitle} Concierge`}
              </span>
              <select
                aria-label="Preview Language"
                className="select"
                style={{ width: 'auto', padding: '3px 8px', fontSize: 11 }}
                value={selectedLang}
                onChange={(e) => setSelectedLang(e.target.value)}
              >
                {Object.entries(LANG_LABELS).map(([code, lbl]) => (
                  <option key={code} value={code}>{lbl}</option>
                ))}
              </select>
            </div>
            <div className="evidence-box" style={{ fontSize: 12.5, borderLeftColor: 'var(--indigo)' }}>
              {liveScript}
            </div>
          </div>

          {/* Layer 3: Live Scannable QR Brochure Preview */}
          <div className="card card-sm" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
            <div>
              <div style={{ fontSize: 11, fontWeight: 700, textTransform: 'uppercase', color: 'var(--ink-muted)' }}>
                Layer 3 &bull; Instant QR Pamphlet
              </div>
              <div style={{ fontWeight: 700, fontSize: 14, marginTop: 2 }}>{liveSectorTitle}</div>
              <div style={{ fontSize: 11.5, color: 'var(--ink-secondary)', marginBottom: 6 }}>
                Ticket: {avgTicket} &bull; Channels: {leadChannels.split(',')[0]}
              </div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={async () => {
                  const res = await fetch(`${getApiBase()}/api/v1/documents/qr-pamphlet/png`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                      business_name: liveSectorTitle,
                      sector_label: liveSectorTitle,
                      headline: `Scan to Book with ${liveSectorTitle}`,
                      booking_url: `${brand.bookingBaseUrl}/${blueprint?.sector_key || 'demo'}`,
                    }),
                  });
                  const blob = await res.blob();
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement('a');
                  a.href = url;
                  a.download = `${brand.name.toLowerCase()}-blueprint-qr.png`;
                  a.click();
                  URL.revokeObjectURL(url);
                }}
              >
                <Globe2 size={12} /> Download PNG
              </button>
            </div>
            <div style={{ width: 64, height: 64, borderRadius: 12, border: '2px solid var(--indigo)', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-subtle)', flexShrink: 0 }}>
              <QrCode size={36} color="var(--indigo)" />
            </div>
          </div>
        </div>
      </div>

      {lockedSuccess && (
        <div className="pill pill-emerald" style={{ marginTop: 14 }}>
          <CheckCircle2 size={14} /> Blueprint locked! Launching your 16-module workspace...
        </div>
      )}
    </div>
  );
}
