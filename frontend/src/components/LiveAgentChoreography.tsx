'use client';

import React, { useEffect, useState } from 'react';
import { Activity, CheckCircle2, Play, Sparkles, Zap } from 'lucide-react';
import { useBrand } from '@/components/BrandMark';
import { AgentUniqueAvatar } from '@/components/AgentAvatars';

interface EngineNodePos {
  id: string;
  label: string;
  x: number;
  y: number;
  accent: string;
}

const ENGINE_NODES: EngineNodePos[] = [
  { id: 'Profibuis Pulse™', label: 'Profibuis Pulse™', x: 96, y: 74, accent: '#059669' },
  { id: 'Profibuis Scout™', label: 'Profibuis Scout™', x: 96, y: 214, accent: '#0D9488' },
  { id: 'Profibuis Morph™', label: 'Profibuis Morph™', x: 280, y: 54, accent: '#4F46E5' },
  { id: 'Profibuis Aegis™', label: 'Profibuis Aegis™', x: 280, y: 174, accent: '#E11D48' },
  { id: 'Profibuis Concierge™', label: 'Profibuis Concierge™', x: 472, y: 64, accent: '#10B981' },
  { id: 'Profibuis Bridge™', label: 'Profibuis Bridge™', x: 472, y: 194, accent: '#0284C7' },
  { id: 'Profibuis Command™', label: 'Profibuis Command™', x: 668, y: 54, accent: '#0EA5E9' },
  { id: 'Profibuis Retain™', label: 'Profibuis Retain™', x: 668, y: 184, accent: '#F97316' },
  { id: 'Profibuis Studio™', label: 'Profibuis Studio™', x: 856, y: 58, accent: '#7C3AED' },
  { id: 'Profibuis Ledger™', label: 'Profibuis Ledger™', x: 856, y: 150, accent: '#2563EB' },
  { id: 'Profibuis Analyst™', label: 'Profibuis Analyst™', x: 856, y: 236, accent: '#0EA5E9' },
  { id: 'Profibuis Sandbox™', label: 'Profibuis Sandbox™', x: 1018, y: 144, accent: '#6366F1' },
];

const CONSTELLATION_PATHS: Array<{ from: string; to: string }> = [
  { from: 'Profibuis Pulse™', to: 'Profibuis Morph™' },
  { from: 'Profibuis Pulse™', to: 'Profibuis Aegis™' },
  { from: 'Profibuis Scout™', to: 'Profibuis Aegis™' },
  { from: 'Profibuis Morph™', to: 'Profibuis Concierge™' },
  { from: 'Profibuis Aegis™', to: 'Profibuis Concierge™' },
  { from: 'Profibuis Aegis™', to: 'Profibuis Bridge™' },
  { from: 'Profibuis Bridge™', to: 'Profibuis Retain™' },
  { from: 'Profibuis Concierge™', to: 'Profibuis Command™' },
  { from: 'Profibuis Concierge™', to: 'Profibuis Retain™' },
  { from: 'Profibuis Command™', to: 'Profibuis Studio™' },
  { from: 'Profibuis Command™', to: 'Profibuis Ledger™' },
  { from: 'Profibuis Retain™', to: 'Profibuis Ledger™' },
  { from: 'Profibuis Command™', to: 'Profibuis Analyst™' },
  { from: 'Profibuis Ledger™', to: 'Profibuis Analyst™' },
  { from: 'Profibuis Studio™', to: 'Profibuis Sandbox™' },
  { from: 'Profibuis Ledger™', to: 'Profibuis Sandbox™' },
  { from: 'Profibuis Analyst™', to: 'Profibuis Sandbox™' },
];

interface ChoreographyScenario {
  id: string;
  triggerLabel: string;
  latencyLabel: string;
  inputEvent: string;
  sqlReceipt: string;
  steps: Array<{
    engine: string;
    thought: string;
    action: string;
  }>;
}

const SCENARIOS: ChoreographyScenario[] = [
  {
    id: 'whatsapp_close',
    triggerLabel: '2-Second WhatsApp Buyer Close',
    latencyLabel: '1.4s E2E',
    inputEvent: '"Hi, looking at Kushaq 1.5 TSI around ₹16.5L for Saturday test drive."',
    sqlReceipt: 'SQL leads#lead_01 • Verified Catalog ₹16,50,000 • BANT 91/100',
    steps: [
      { engine: 'Profibuis Aegis™', thought: 'Inspecting DPDP/TRAI opt-out suppression & injection hygiene.', action: 'Cleared consent & safety firewall in 4ms.' },
      { engine: 'Profibuis Morph™', thought: 'Applying locked Dealership stages & BANT scoring weights.', action: 'Routed buyer into "Test Drive Booked" schema.' },
      { engine: 'Profibuis Concierge™', thought: 'Matching exact showroom stock without price guesswork.', action: 'Sent verified ₹16,50,000 quote & Saturday 11:30 AM slot.' },
      { engine: 'Profibuis Command™', thought: 'Attaching verbatim WhatsApp receipt to audit ledger.', action: 'Logged 96% confidence dotted-underline proof.' },
    ],
  },
  {
    id: 'b2b_xray',
    triggerLabel: 'Autonomous B2B Website X-Ray',
    latencyLabel: '1.8s Verify',
    inputEvent: 'Audit CNC & fleet accounts in Chennai for funnel gaps (ICP >= 85).',
    sqlReceipt: 'SQL outreach_prospects#pros_01 • ICP Fit 92/100 • Touch 1/3',
    steps: [
      { engine: 'Profibuis Scout™', thought: 'Crawling public catalog & lead capture gaps cleanly.', action: 'Detected 48 CNC SKUs lacking booking link on Southern Gears.' },
      { engine: 'Profibuis Aegis™', thought: 'Enforcing brand-safe non-disparagement & opt-out guardrails.', action: 'Verified clean copy & 90-day cooldown policy.' },
      { engine: 'Profibuis Bridge™', thought: 'Normalizing firmographic & contact rows cleanly.', action: 'Synced account hierarchy into Companies module.' },
      { engine: 'Profibuis Studio™', thought: 'Generating pre-configured 60s preview flyer.', action: 'Attached consultative Touch 1 QR preview.' },
    ],
  },
  {
    id: 'rotting_rescue',
    triggerLabel: 'Rotting Deal Rescue',
    latencyLabel: '0.9s Sweep',
    inputEvent: 'Quote #Q-2026-118 (Priya Subramanian • ₹11,20,000) inactive 52 hours.',
    sqlReceipt: 'SQL tasks#tsk_02 & autopilot_objectives#obj_01 • SLA Guard',
    steps: [
      { engine: 'Profibuis Retain™', thought: 'Checking deal aging against 2-Hour Human Takeover lock.', action: 'Flagged 52h quote decay; Human Takeover clear.' },
      { engine: 'Profibuis Pulse™', thought: 'Computing recovery priority vs 8:00 AM executive briefing.', action: 'Escalated ₹11,20,000 Slavia lease recovery alert.' },
      { engine: 'Profibuis Concierge™', thought: 'Drafting polite check-in from verified quote PDF.', action: 'Queued 1-click owner approval draft.' },
      { engine: 'Profibuis Sandbox™', thought: 'Validating flow safety in isolated staging environment.', action: 'Confirmed zero regression before live dispatch.' },
    ],
  },
  {
    id: 'bi_gst_quote',
    triggerLabel: 'Boardroom BI & GST Quote',
    latencyLabel: '0.7s Render',
    inputEvent: 'Run NL-to-SQL stage pivot & issue Tier 2 Growth PRF- GST invoice.',
    sqlReceipt: 'SQL billing_invoices#PRF-202612 • ₹999 Pilot Credit • 0% SQL Mutation',
    steps: [
      { engine: 'Profibuis Analyst™', thought: 'Validating read-only SELECT pipeline aggregation via AST check.', action: 'Computed ₹39,10,000 OLAP cross-tab & Boardroom PDF.' },
      { engine: 'Profibuis Ledger™', thought: 'Applying 100% Live Pilot credit + 18% GST arithmetic.', action: 'Issued PRF- Razorpay/UPI invoice & PDF.' },
      { engine: 'Profibuis Studio™', thought: 'Rendering high-DPI scannable PNG & print QR flyer.', action: 'Generated instant WhatsApp flyer in <1s.' },
      { engine: 'Profibuis Sandbox™', thought: 'Verifying double-entry Tally XML & invoice hash.', action: 'Confirmed 100% deterministic settlement trace.' },
    ],
  },
];

function nodeById(id: string): EngineNodePos {
  return ENGINE_NODES.find((n) => n.id === id) || ENGINE_NODES[0];
}

function bezierBetween(a: EngineNodePos, b: EngineNodePos): string {
  const dx = (b.x - a.x) * 0.45;
  return `M ${a.x} ${a.y} C ${a.x + dx} ${a.y}, ${b.x - dx} ${b.y}, ${b.x} ${b.y}`;
}

export function LiveAgentChoreography({ compact = false }: { compact?: boolean }) {
  const brand = useBrand();
  const [scenarioIdx, setScenarioIdx] = useState(0);
  const [stepIdx, setStepIdx] = useState(0);
  const [playing, setPlaying] = useState(true);

  const activeScenario = SCENARIOS[scenarioIdx];
  const activeStep = activeScenario.steps[stepIdx] || activeScenario.steps[0];
  const activeNodeSet = new Set(activeScenario.steps.map((s) => s.engine));

  useEffect(() => {
    if (!playing) return;
    const timer = setInterval(() => {
      setStepIdx((prev) => (prev + 1) % activeScenario.steps.length);
    }, 1800);
    return () => clearInterval(timer);
  }, [playing, scenarioIdx, activeScenario.steps.length]);

  function triggerScenario(idx: number) {
    setScenarioIdx(idx);
    setStepIdx(0);
    setPlaying(true);
  }

  return (
    <div className="spatial-stage" style={{ padding: compact ? 20 : 28 }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-end',
          flexWrap: 'wrap',
          gap: 14,
          marginBottom: 20,
        }}
      >
        <div>
          <div className="eyebrow" style={{ marginBottom: 4 }}>
            <Activity size={13} /> {brand.name} Interactive Neural Workflow Stage &bull; All 12 Engines Live
          </div>
          <h2 style={{ fontSize: compact ? '1.35rem' : 'clamp(1.45rem, 2.5vw, 1.85rem)', margin: 0 }}>
            Watch All 12 Iconic {brand.name} Engines Coordinate Live
          </h2>
        </div>

        <div className="pill-group" role="group" aria-label="Interactive Trigger Scenarios">
          {SCENARIOS.map((sc, idx) => {
            const active = scenarioIdx === idx;
            return (
              <button
                key={sc.id}
                type="button"
                className={`btn btn-sm ${active ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => triggerScenario(idx)}
              >
                <Zap size={12} /> {sc.triggerLabel}
              </button>
            );
          })}
        </div>
      </div>

      {/* Animated Glowing SVG Bezier Constellation (12 Nodes) */}
      <div
        className="dot-canvas"
        style={{
          borderRadius: 16,
          border: '1px solid var(--glass-border)',
          padding: '14px 10px',
          marginBottom: 18,
          overflowX: 'auto',
        }}
      >
        <svg
          viewBox="0 0 1120 278"
          style={{ width: '100%', minWidth: 720, height: 'auto', display: 'block' }}
          role="img"
          aria-label="12 Profibuis Engines Neural Choreography Map"
        >
          <defs>
            <linearGradient id="neuralPulseGrad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#4F46E5" />
              <stop offset="50%" stopColor="#0EA5E9" />
              <stop offset="100%" stopColor="#10B981" />
            </linearGradient>
            <filter id="softGlow">
              <feGaussianBlur stdDeviation="2.5" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {CONSTELLATION_PATHS.map((edge) => {
            const a = nodeById(edge.from);
            const b = nodeById(edge.to);
            const isHighlighted = activeNodeSet.has(edge.from) && activeNodeSet.has(edge.to);
            const d = bezierBetween(a, b);
            return (
              <g key={`${edge.from}->${edge.to}`}>
                <path d={d} fill="none" stroke="var(--border-hairline)" strokeWidth="1.8" />
                {isHighlighted && (
                  <>
                    <path
                      d={d}
                      fill="none"
                      stroke="url(#neuralPulseGrad)"
                      strokeWidth="2.8"
                      strokeLinecap="round"
                      className="svg-stream-active"
                      filter="url(#softGlow)"
                    />
                    <circle r="4.2" fill="#10B981" filter="url(#softGlow)">
                      <animateMotion dur="2.1s" repeatCount="indefinite" path={d} />
                    </circle>
                  </>
                )}
              </g>
            );
          })}

          {ENGINE_NODES.map((node) => {
            const isCurrent = activeStep.engine === node.id;
            const inFlow = activeNodeSet.has(node.id);
            return (
              <g
                key={node.id}
                style={{ cursor: 'pointer' }}
                onClick={() => {
                  const foundIdx = activeScenario.steps.findIndex((s) => s.engine === node.id);
                  if (foundIdx >= 0) {
                    setStepIdx(foundIdx);
                    setPlaying(false);
                  } else {
                    const scIdx = SCENARIOS.findIndex((sc) => sc.steps.some((st) => st.engine === node.id));
                    if (scIdx >= 0) {
                      setScenarioIdx(scIdx);
                      const stI = SCENARIOS[scIdx].steps.findIndex((st) => st.engine === node.id);
                      setStepIdx(Math.max(0, stI));
                      setPlaying(false);
                    }
                  }
                }}
              >
                {isCurrent && (
                  <rect
                    x={node.x - 86}
                    y={node.y - 25}
                    width="172"
                    height="50"
                    rx="13"
                    fill="none"
                    stroke={node.accent}
                    strokeWidth="2"
                    strokeOpacity="0.55"
                  />
                )}
                <rect
                  x={node.x - 80}
                  y={node.y - 20}
                  width="160"
                  height="40"
                  rx="10"
                  fill={isCurrent ? 'var(--bg-surface)' : 'var(--glass-elevated)'}
                  stroke={isCurrent ? node.accent : inFlow ? 'var(--border-strong)' : 'var(--border-hairline)'}
                  strokeWidth={isCurrent ? '2.2' : '1.2'}
                />
                <circle cx={node.x - 63} cy={node.y} r="5.5" fill={isCurrent || inFlow ? node.accent : 'var(--ink-muted)'} />
                <text
                  x={node.x - 51}
                  y={node.y + 4}
                  fontSize="11"
                  fontWeight={isCurrent ? '700' : '600'}
                  fill="var(--ink-primary)"
                  fontFamily="Inter, sans-serif"
                >
                  {node.label}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Live Floating Execution Cards */}
      <div className="grid-2" style={{ gap: 16, alignItems: 'stretch' }}>
        <div className="card card-sm" style={{ borderColor: 'var(--border-strong)', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10, gap: 10, flexWrap: 'wrap' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: 10 }}>
                <AgentUniqueAvatar
                  agentKey={activeStep.engine}
                  name={activeStep.engine}
                  color={nodeById(activeStep.engine).accent}
                  size={40}
                  active
                />
                <span className="pill pill-indigo">
                  <Sparkles size={11} /> {activeStep.engine} ({stepIdx + 1}/{activeScenario.steps.length})
                </span>
              </span>
              <span className="pill pill-emerald mono">{activeScenario.latencyLabel}</span>
            </div>
            <div style={{ fontSize: 12.5, color: 'var(--ink-muted)', marginBottom: 6 }}>
              <strong>Inbound Trigger:</strong> {activeScenario.inputEvent}
            </div>
            <div style={{ fontSize: 13.5, color: 'var(--ink-primary)', fontWeight: 600, marginBottom: 4 }}>
              Reasoning: <span style={{ fontWeight: 400, color: 'var(--ink-secondary)' }}>{activeStep.thought}</span>
            </div>
            <div style={{ fontSize: 13.5, color: 'var(--emerald)', fontWeight: 600 }}>
              Verified Action: {activeStep.action}
            </div>
          </div>

          <div
            style={{
              marginTop: 12,
              paddingTop: 10,
              borderTop: '1px solid var(--border-hairline)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: 8,
            }}
          >
            <span className="mono evidence-trigger" style={{ fontSize: 11.5, color: 'var(--ink-secondary)' }}>
              {activeScenario.sqlReceipt}
            </span>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setPlaying((p) => !p)}>
              <Play size={11} /> {playing ? 'Pause Stream' : 'Resume Stream'}
            </button>
          </div>
        </div>

        <div className="card card-sm" style={{ display: 'grid', gap: 10 }}>
          <div style={{ fontSize: 11.5, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em', color: 'var(--ink-muted)' }}>
            Execution Relay Sequence
          </div>
          {activeScenario.steps.map((st, idx) => {
            const done = idx < stepIdx;
            const cur = idx === stepIdx;
            return (
              <button
                key={st.engine}
                type="button"
                onClick={() => {
                  setStepIdx(idx);
                  setPlaying(false);
                }}
                style={{
                  textAlign: 'left',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  gap: 10,
                  padding: '10px 14px',
                  borderRadius: 11,
                  border: `1.5px solid ${cur ? 'var(--indigo)' : 'var(--border-hairline)'}`,
                  background: cur ? 'var(--indigo-soft)' : 'var(--bg-subtle)',
                  cursor: 'pointer',
                  color: 'var(--ink-primary)',
                  transition: 'all 0.2s var(--ease-architectural)',
                }}
              >
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: 9, fontSize: 13, fontWeight: cur ? 700 : 500 }}>
                  <AgentUniqueAvatar
                    agentKey={st.engine}
                    name={st.engine}
                    color={nodeById(st.engine).accent}
                    size={26}
                    active={cur}
                  />
                  {idx + 1}. {st.engine}
                </span>
                <span className={`pill ${cur ? 'pill-indigo' : done ? 'pill-emerald' : 'pill-sky'}`} style={{ fontSize: 10.5, padding: '4px 10px' }}>
                  {cur ? 'Executing' : done ? <><CheckCircle2 size={10} /> Verified</> : 'Queued'}
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
