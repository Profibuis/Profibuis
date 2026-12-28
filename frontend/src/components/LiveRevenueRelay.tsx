'use client';

import React, { useState } from 'react';
import { ArrowRight, CheckCircle2, CreditCard, QrCode, ShieldCheck, Sparkles, Zap } from 'lucide-react';

const RELAY_HOPS = [
  {
    id: 'aegis',
    engine: 'Profibuis Aegis™',
    color: '#E11D48',
    icon: <ShieldCheck size={17} />,
    title: 'Screen & Protect',
    detail: 'Verifies privacy consent, blocks spam probes, and enforces anti-poaching contact masking before data enters your pipeline.',
  },
  {
    id: 'morph',
    engine: 'Profibuis Morph™',
    color: '#4F46E5',
    icon: <Sparkles size={17} />,
    title: 'Adapt Schema',
    detail: 'Maps every inbound inquiry to your industry-specific pipeline stages, custom fields, and BANT rules in <60s.',
  },
  {
    id: 'concierge',
    engine: 'Profibuis Concierge™',
    color: '#10B981',
    icon: <Zap size={17} />,
    title: 'Qualify in 1.4s',
    detail: 'Replies across WhatsApp, Web & Email in 10 languages with dotted-underline price receipts and instant slot booking.',
  },
  {
    id: 'studio',
    engine: 'Profibuis Studio™',
    color: '#7C3AED',
    icon: <QrCode size={17} />,
    title: 'Engage & Brand',
    detail: 'Generates scannable WhatsApp PNG and print PDF pamphlets tailored to the prospect’s exact inquiry.',
  },
  {
    id: 'ledger',
    engine: 'Profibuis Ledger™',
    color: '#2563EB',
    icon: <CreditCard size={17} />,
    title: 'Close & Invoice',
    detail: 'Issues fixed-price Razorpay/Stripe checkout links, compliant GST/VAT PDF invoices, and Tally/QuickBooks/Xero sync.',
  },
];

export function LiveRevenueRelay() {
  const [activeId, setActiveId] = useState('concierge');
  const activeHop = RELAY_HOPS.find((h) => h.id === activeId) || RELAY_HOPS[0];

  return (
    <div className="card" style={{ padding: 28, borderColor: 'var(--border-strong)', background: 'var(--bg-surface)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <div>
          <div className="eyebrow">Autonomous Architecture &bull; Interactive Flow</div>
          <h2 style={{ fontSize: '1.75rem', margin: 0 }}>Live Revenue Relay</h2>
          <p style={{ margin: '6px 0 0', fontSize: 14 }}>
            Watch how every inbound lead travels seamlessly across Profibuis engines from initial inquiry to verified payment.
          </p>
        </div>
        <span className="pill pill-emerald">
          <span className="pill-dot" /> Live Data Pulse Active
        </span>
      </div>

      {/* Animated SVG Data Relay Diagram */}
      <div style={{ background: 'var(--bg-subtle)', border: '1px solid var(--border-hairline)', borderRadius: 14, padding: '18px 14px', marginBottom: 18, overflowX: 'auto' }}>
        <svg viewBox="0 0 980 120" style={{ width: '100%', minWidth: 680, height: 'auto', display: 'block' }} role="img" aria-label="Profibuis Live Revenue Relay Diagram">
          <defs>
            <linearGradient id="relayTrack" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#E11D48" />
              <stop offset="25%" stopColor="#4F46E5" />
              <stop offset="50%" stopColor="#10B981" />
              <stop offset="75%" stopColor="#7C3AED" />
              <stop offset="100%" stopColor="#2563EB" />
            </linearGradient>
          </defs>

          {/* Connecting Track */}
          <path id="relayPath" d="M 95 54 C 210 18, 290 90, 490 54 C 690 18, 770 90, 885 54" fill="none" style={{ stroke: 'var(--border-hairline)' }} strokeWidth="4" />
          <path d="M 95 54 C 210 18, 290 90, 490 54 C 690 18, 770 90, 885 54" fill="none" stroke="url(#relayTrack)" strokeWidth="2.5" strokeDasharray="6 6" opacity="0.65" />

          {/* Animated Traveling Data Pulses */}
          <circle r="6" style={{ fill: 'var(--indigo)' }}>
            <animateMotion dur="4.2s" repeatCount="indefinite" path="M 95 54 C 210 18, 290 90, 490 54 C 690 18, 770 90, 885 54" />
          </circle>
          <circle r="4.5" fill="#10B981">
            <animateMotion dur="4.2s" begin="1.4s" repeatCount="indefinite" path="M 95 54 C 210 18, 290 90, 490 54 C 690 18, 770 90, 885 54" />
          </circle>

          {RELAY_HOPS.map((hop, idx) => {
            const cx = 95 + idx * 197.5;
            const isSel = hop.id === activeId;
            return (
              <g key={hop.id} style={{ cursor: 'pointer' }} onClick={() => setActiveId(hop.id)}>
                <rect
                  x={cx - 76}
                  y={24}
                  width={152}
                  height={62}
                  rx={12}
                  style={{ fill: 'var(--bg-surface)', stroke: isSel ? hop.color : 'var(--border-hairline)', transition: 'stroke 200ms ease' }}
                  strokeWidth={isSel ? 2.5 : 1.2}
                />
                <circle cx={cx - 54} cy={46} r={7} fill={hop.color} />
                <text x={cx - 40} y={50} fontSize="12" fontWeight="700" style={{ fill: 'var(--ink-primary)' }} fontFamily="Inter, sans-serif">
                  {hop.engine.replace('Profibuis ', '')}
                </text>
                <text x={cx - 58} y={71} fontSize="11" style={{ fill: 'var(--ink-secondary)' }} fontFamily="Inter, sans-serif">
                  {hop.title}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Hop Buttons + Active Explanation */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginBottom: 14 }}>
        {RELAY_HOPS.map((hop, idx) => (
          <React.Fragment key={hop.id}>
            <button
              type="button"
              onClick={() => setActiveId(hop.id)}
              className={`btn btn-sm ${activeId === hop.id ? 'btn-primary' : 'btn-secondary'}`}
              style={activeId === hop.id ? { background: hop.color, borderColor: hop.color } : {}}
            >
              {hop.icon} {hop.engine}
            </button>
            {idx < RELAY_HOPS.length - 1 && (
              <span style={{ alignSelf: 'center', color: 'var(--ink-muted)' }}>
                <ArrowRight size={14} />
              </span>
            )}
          </React.Fragment>
        ))}
      </div>

      <div className="evidence-box" style={{ borderLeftColor: activeHop.color, display: 'flex', alignItems: 'center', gap: 10 }}>
        <CheckCircle2 size={18} color={activeHop.color} style={{ flexShrink: 0 }} />
        <div>
          <strong>{activeHop.engine} — {activeHop.title}:</strong> {activeHop.detail}
        </div>
      </div>
    </div>
  );
}
