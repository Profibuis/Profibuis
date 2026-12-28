'use client';

import React, { useEffect, useMemo, useState } from 'react';
import { Pause, Play } from 'lucide-react';
import { ProfibuisMark } from '@/components/BrandMark';
import { AgentUniqueAvatar } from '@/components/AgentAvatars';

/**
 * The Profibuis Agent Ring: 12 digital twin agents seated around your business,
 * passing one customer journey hand to hand, live.
 */

type Agent = {
  id: string;
  name: string;
  twinOf: string;
  color: string;
  glyph: string; // inline SVG path (24px box) for the role badge
  doing: string;
  result: string;
};

const AGENTS: Agent[] = [
  { id: 'morph', name: 'Morph™', twinOf: 'your operations setup lead', color: '#6366F1', glyph: 'M4 7h10M4 12h16M4 17h7M17 4l3 3-3 3',
    doing: 'Reading your business type and shaping pipelines, fields and replies to fit it.', result: 'Workspace ready in 60 seconds' },
  { id: 'scout', name: 'Scout™', twinOf: 'your prospecting rep', color: '#0EA5E9', glyph: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
    doing: 'Finding businesses that match your best customers, and checking they can be contacted.', result: '24 high-fit prospects found' },
  { id: 'concierge', name: 'Concierge™', twinOf: 'your front-desk advisor', color: '#10B981', glyph: 'M4 5h16v11H8l-4 4z',
    doing: 'Answering a new WhatsApp enquiry with verified prices and an open slot.', result: 'Replied in under 2 seconds' },
  { id: 'studio', name: 'Studio™', twinOf: 'your marketing designer', color: '#EC4899', glyph: 'M4 4h16v16H4zM4 15l5-5 4 4 3-3 4 4',
    doing: 'Designing a personalised brochure with a QR code for this buyer.', result: 'Brochure PDF attached' },
  { id: 'command', name: 'Command™', twinOf: 'your sales manager', color: '#8B5CF6', glyph: 'M4 19V9M10 19V5M16 19v-7M22 19H2',
    doing: 'Moving the deal to the right stage and assigning the best person to it.', result: 'Deal moved to Test drive' },
  { id: 'pulse', name: 'Pulse™', twinOf: 'your follow-up coordinator', color: '#F59E0B', glyph: 'M3 12h4l3-7 4 14 3-7h4',
    doing: 'Spotting that the buyer went quiet and lining up a gentle nudge.', result: 'Follow-up scheduled for 10 AM' },
  { id: 'aegis', name: 'Aegis™', twinOf: 'your compliance officer', color: '#EF4444', glyph: 'M12 3l8 3v6c0 4.5-3.3 8.3-8 9-4.7-.7-8-4.5-8-9V6z',
    doing: 'Checking consent, do-not-disturb rules and masking phone numbers.', result: 'Privacy check passed' },
  { id: 'ledger', name: 'Ledger™', twinOf: 'your accountant', color: '#14B8A6', glyph: 'M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6',
    doing: 'Applying the pilot credit and GST, and issuing the PRF- invoice.', result: 'Invoice PRF-2026-0142 sent' },
  { id: 'bridge', name: 'Bridge™', twinOf: 'your systems integrator', color: '#3B82F6', glyph: 'M4 17c3-6 13-6 16 0M4 17v3M20 17v3M12 11V6',
    doing: 'Syncing the paid invoice to your accounting software and spreadsheets.', result: 'Books updated' },
  { id: 'retain', name: 'Retain™', twinOf: 'your customer success lead', color: '#22C55E', glyph: 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z',
    doing: 'Booking a day-10 check-in so the new customer feels looked after.', result: 'Check-in on 22 Dec' },
  { id: 'analyst', name: 'Analyst™', twinOf: 'your business analyst', color: '#A855F7', glyph: 'M4 19V5M4 19h16M8 15l4-4 3 3 5-6',
    doing: 'Turning this week’s deals into a plain-English report for the owner.', result: 'CEO digest ready' },
  { id: 'sandbox', name: 'Sandbox™', twinOf: 'your quality tester', color: '#64748B', glyph: 'M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3',
    doing: 'Rehearsing tomorrow’s automations safely before they touch real customers.', result: 'All 12 steps verified' },
];

const STEP_MS = 2400;

function AgentCharacter({ agent, active, size }: { agent: Agent; active: boolean; size: number }) {
  return (
    <AgentUniqueAvatar
      agentKey={agent.id}
      name={agent.name}
      color={agent.color}
      size={size}
      active={active}
      glyph={agent.glyph}
    />
  );
}

export function AgentRing() {
  const [active, setActive] = useState(0);
  const [playing, setPlaying] = useState(true);
  const [completed, setCompleted] = useState(0);

  useEffect(() => {
    const reduce = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    if (reduce) setPlaying(false);
  }, []);

  useEffect(() => {
    if (!playing) return;
    const t = window.setInterval(() => {
      setActive((i) => {
        const next = (i + 1) % AGENTS.length;
        if (next === 0) setCompleted((c) => c + 1);
        return next;
      });
    }, STEP_MS);
    return () => window.clearInterval(t);
  }, [playing]);

  const agent = AGENTS[active];
  const next = AGENTS[(active + 1) % AGENTS.length];

  // Arc from the active agent to the next one (ring radius 42 in a 100x100 box)
  const arc = useMemo(() => {
    const a0 = (active * 30 - 90) * (Math.PI / 180);
    const a1 = ((active + 1) * 30 - 90) * (Math.PI / 180);
    const p = (a: number) => `${50 + 42 * Math.cos(a)} ${50 + 42 * Math.sin(a)}`;
    return `M ${p(a0)} A 42 42 0 0 1 ${p(a1)}`;
  }, [active]);

  return (
    <div className="agent-ring-layout">
      <div className="agent-ring-stage" role="group" aria-label="Twelve Profibuis agents working in a ring">
        <svg className="agent-ring-track" viewBox="0 0 100 100" aria-hidden="true">
          <circle cx="50" cy="50" r="42" fill="none" style={{ stroke: 'var(--border-hairline)' }} strokeWidth="0.6" strokeDasharray="1 1.6" />
          <circle cx="50" cy="50" r="24" fill="none" style={{ stroke: 'var(--indigo-soft)' }} strokeWidth="9" />
          <path key={active} d={arc} fill="none" stroke={agent.color} strokeWidth="1.1" strokeLinecap="round" className="agent-ring-handoff" />
        </svg>

        <div className="agent-ring-core">
          <ProfibuisMark size={52} title="Profibuis" />
          <div className="agent-ring-core-label">Your business</div>
          <div className="agent-ring-core-sub mono">{completed > 0 ? `${completed} journey${completed > 1 ? 's' : ''} completed` : '1 customer journey'}</div>
        </div>

        {AGENTS.map((a, i) => {
          const angle = (i * 30 - 90) * (Math.PI / 180);
          const isActive = i === active;
          return (
            <button
              key={a.id}
              type="button"
              className={`agent-ring-seat ${isActive ? 'is-active' : ''} ${i < active ? 'is-done' : ''}`}
              style={{ left: `${50 + 42 * Math.cos(angle)}%`, top: `${50 + 42 * Math.sin(angle)}%`, ['--agent' as string]: a.color }}
              onClick={() => {
                setActive(i);
                setPlaying(false);
              }}
              aria-pressed={isActive}
              aria-label={`${a.name}, digital twin of ${a.twinOf}`}
            >
              <AgentCharacter agent={a} active={isActive} size={56} />
              <span className="agent-ring-name">{a.name}</span>
            </button>
          );
        })}
      </div>

      <div className="agent-ring-panel card">
        <div className="agent-ring-panel-head">
          <span className="eyebrow" style={{ margin: 0 }}>
            Step {active + 1} of 12 &bull; live
          </span>
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => setPlaying((p) => !p)} aria-label={playing ? 'Pause the ring' : 'Play the ring'}>
            {playing ? <Pause size={14} /> : <Play size={14} />} {playing ? 'Pause' : 'Play'}
          </button>
        </div>

        <div key={agent.id} className="agent-ring-panel-body">
          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            <AgentCharacter agent={agent} active size={64} />
            <div>
              <h3 style={{ margin: 0, fontSize: 22 }}>Profibuis {agent.name}</h3>
              <div style={{ fontSize: 14, color: 'var(--ink-secondary)' }}>Digital twin of {agent.twinOf}</div>
            </div>
          </div>
          <p style={{ margin: '18px 0 0', fontSize: 15.5, color: 'var(--ink-primary)' }}>{agent.doing}</p>
          <div className="agent-ring-result">
            <span className="pill-dot" style={{ background: 'var(--emerald)' }} /> {agent.result}
          </div>
          <div style={{ marginTop: 18, fontSize: 13.5, color: 'var(--ink-secondary)' }}>
            Hands over to <strong style={{ color: next.color }}>{next.name}</strong> &rarr;
          </div>
        </div>

        <ol className="agent-ring-progress" aria-label="Journey progress">
          {AGENTS.map((a, i) => (
            <li key={a.id} title={a.name} style={{ background: i <= active ? a.color : 'var(--border-hairline)' }} />
          ))}
        </ol>
        <p style={{ margin: '14px 0 0', fontSize: 12.5, color: 'var(--ink-muted)' }}>
          Every step is logged, and anything that reaches a customer waits for your approval. Click any agent to see its job.
        </p>
      </div>
    </div>
  );
}
