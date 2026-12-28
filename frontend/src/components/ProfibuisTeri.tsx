'use client';

import React, { useEffect, useRef, useState } from 'react';
import {
  CheckCircle2,
  Headphones,
  Pencil,
  Send,
  ShieldCheck,
  Sparkles,
  ThumbsUp,
  X,
  Zap,
} from 'lucide-react';
import { apiFetch, getApiBase } from '@/lib/api';

function TeriMascot({ size = 28, active = false }: { size?: number; active?: boolean }) {
  const [imgBroken, setImgBroken] = useState(false);
  return (
    <span
      aria-hidden="true"
      className={active ? 'teri-creature-pulse' : ''}
      style={{
        position: 'relative',
        width: size,
        height: size,
        borderRadius: '50%',
        padding: 2.5,
        background: 'linear-gradient(135deg, var(--indigo), var(--emerald))',
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
        boxShadow: '0 4px 14px var(--indigo-glow)',
      }}
    >
      <span
        style={{
          position: 'absolute',
          top: -3,
          right: -2,
          width: Math.max(8, Math.round(size * 0.28)),
          height: Math.max(8, Math.round(size * 0.28)),
          borderRadius: '50%',
          background: '#34D399',
          border: '2px solid var(--bg-surface)',
          boxShadow: '0 0 8px rgba(52, 211, 153, 0.8)',
        }}
      />
      {!imgBroken ? (
        <img
          src="/images/teri-creature.jpg"
          alt="Profibuis Teri"
          onError={() => setImgBroken(true)}
          style={{
            width: '100%',
            height: '100%',
            borderRadius: '50%',
            objectFit: 'cover',
            objectPosition: 'center top',
            display: 'block',
          }}
        />
      ) : (
        <svg viewBox="0 0 40 40" style={{ width: '100%', height: '100%', borderRadius: '50%', display: 'block' }}>
          <circle cx="20" cy="20" r="20" fill="#4F46E5" />
          <text x="20" y="25" textAnchor="middle" fill="#FFFFFF" fontSize="15" fontWeight="800" fontFamily="Inter, sans-serif">T</text>
        </svg>
      )}
    </span>
  );
}

interface TeriMessage {
  role: 'teri' | 'user';
  text: string;
  question_for?: string;
  intent_label?: string;
  latency_ms?: number;
  learned_verified?: boolean;
  feedback_saved?: boolean;
  mini_preview?: {
    sector_label: string;
    stages: string[];
    fields?: string[];
    bot_name: string;
    sample_reply: string;
    visual_image?: string;
  } | null;
  data_preview?: any;
  action_chips?: Array<{ id: string; label: string; tone: string }>;
}

export interface ProfibuisTeriProps {
  mode: 'public' | 'workspace';
  currency?: string;
  activeModule?: string;
  onWorkspaceRefresh?: () => void;
}

export function ProfibuisTeri({
  mode,
  currency = 'INR',
  activeModule = 'command',
  onWorkspaceRefresh,
}: ProfibuisTeriProps) {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [errorBanner, setErrorBanner] = useState('');
  const [teachingIdx, setTeachingIdx] = useState<number | null>(null);
  const [teachDraft, setTeachDraft] = useState('');
  const streamRef = useRef<HTMLDivElement | null>(null);
  const [messages, setMessages] = useState<TeriMessage[]>([
    {
      role: 'teri',
      text:
        mode === 'public'
          ? "Hi! I'm Profibuis Teri™, your 24/7 self-learning companion. Ask me about our 60-second setup, fixed plans (₹999/$19 to ₹19,500/$349), or type any industry for an instant preview!"
          : "Hi! I'm Profibuis Teri™, your 24/7 self-learning operations companion. Ask a BI question, diagnose integrations, resend a PRF- quote, or click any 1-click action chip below!",
      action_chips:
        mode === 'workspace'
          ? [
              { id: 'revive_stalled_deals', label: 'Revive Stalled Deals', tone: 'indigo' },
              { id: 'fix_and_retry', label: 'Fix & Retry', tone: 'sky' },
              { id: 'human_takeover', label: '2-Hour Human Takeover', tone: 'amber' },
              { id: 'generate_qr_flyer', label: 'Generate QR Flyer', tone: 'emerald' },
            ]
          : [],
    },
  ]);

  const quickPrompts =
    mode === 'public'
      ? ['Pricing & 14-day pilot', 'Solar EPC 60s preview', 'DPDP & GDPR data safety']
      : ['Show pipeline value by stage', 'Diagnose integrations & tokens', 'Resend PRF- quote ticket'];

  useEffect(() => {
    if (!open) return;
    const el = streamRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages, busy, open]);

  async function sendQuestion(promptText?: string) {
    const q = (promptText ?? input).trim();
    if (!q || busy) return;
    setErrorBanner('');
    setInput('');
    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    setBusy(true);
    try {
      const historyPayload = messages.slice(-6).map((m) => ({
        role: m.role === 'user' ? 'user' : 'assistant',
        content: m.text,
      }));
      const res = await apiFetch('/api/v1/teri/chat', {
        method: 'POST',
        body: JSON.stringify({
          message: q,
          mode,
          currency,
          active_module: activeModule,
          history: historyPayload,
        }),
      });
      setMessages((prev) => [
        ...prev,
        {
          role: 'teri',
          text: res.reply,
          question_for: q,
          intent_label: res.intent_label || undefined,
          latency_ms: res.latency_ms || undefined,
          learned_verified: Boolean(res.learned_verified),
          mini_preview: res.mini_preview || null,
          data_preview: res.data_preview || null,
          action_chips: Array.isArray(res.action_chips) ? res.action_chips : [],
        },
      ]);
    } catch (err: any) {
      let blockedMsg = err?.message || 'Blocked by Profibuis Aegis™ safety shield.';
      try {
        const parsed = JSON.parse(blockedMsg);
        if (parsed?.detail) blockedMsg = String(parsed.detail);
      } catch {
        // Already plain text
      }
      setErrorBanner(blockedMsg);
      setMessages((prev) => [
        ...prev,
        { role: 'teri', text: `Safety Shield Notice: ${blockedMsg}` },
      ]);
    } finally {
      setBusy(false);
    }
  }

  async function submitFeedback(idx: number, feedbackType: 'helpful' | 'teach', correctionText = '') {
    const msg = messages[idx];
    if (!msg || msg.role !== 'teri' || !msg.question_for || busy) return;
    setBusy(true);
    setErrorBanner('');
    try {
      const res = await apiFetch('/api/v1/teri/feedback', {
        method: 'POST',
        body: JSON.stringify({
          question: msg.question_for,
          answer: msg.text,
          feedback_type: feedbackType,
          correction: correctionText,
        }),
      });
      setMessages((prev) =>
        prev.map((item, i) =>
          i === idx
            ? {
                ...item,
                text: res.learned_answer || item.text,
                learned_verified: true,
                feedback_saved: true,
              }
            : item,
        ),
      );
      setTeachingIdx(null);
      setTeachDraft('');
    } catch (err: any) {
      setErrorBanner(err?.message || 'Could not save Teri™ learning feedback.');
    } finally {
      setBusy(false);
    }
  }

  async function runChipAction(actionId: string) {
    if (busy) return;
    setBusy(true);
    setErrorBanner('');
    try {
      const res = await apiFetch('/api/v1/teri/execute', {
        method: 'POST',
        body: JSON.stringify({
          action_id: actionId,
          note: `Triggered via Profibuis Teri™ (${mode})`,
        }),
      });
      setMessages((prev) => [
        ...prev,
        {
          role: 'teri',
          text: res.message || 'Completed cleanly.',
          data_preview: res.download_url ? { type: 'qr_ready', url: res.download_url } : null,
        },
      ]);
      onWorkspaceRefresh?.();
    } catch (err: any) {
      setErrorBanner(err?.message || 'Action failed safely.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div
      style={{
        position: 'fixed',
        right: 16,
        bottom: 76,
        zIndex: 70,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-end',
        gap: 10,
      }}
    >
      {open && (
        <section
          aria-label="Profibuis Teri Assistant Drawer"
          className="card"
          style={{
            width: 'min(410px, calc(100vw - 32px))',
            maxHeight: 'min(500px, calc(100vh - 180px))',
            padding: 0,
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            borderColor: 'var(--border-strong)',
            boxShadow: 'var(--shadow-md)',
          }}
        >
          {/* Teri Header */}
          <div
            style={{
              padding: '13px 16px',
              borderBottom: '1px solid var(--border-hairline)',
              background: 'var(--bg-subtle)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 10,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <TeriMascot size={36} active={busy} />
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <strong style={{ fontSize: 14, color: 'var(--ink-primary)' }}>Profibuis Teri™</strong>
                  <span className="pill pill-emerald" style={{ fontSize: 10, padding: '2px 7px' }}>
                    <span className="pill-dot" /> {busy ? 'Thinking' : 'Live NLP'}
                  </span>
                </div>
                <div style={{ fontSize: 11.5, color: 'var(--ink-muted)' }}>
                  Self-Learning Humanoid Super-AI Companion
                </div>
              </div>
            </div>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              style={{ padding: '5px 8px' }}
              onClick={() => setOpen(false)}
              aria-label="Close Profibuis Teri"
            >
              <X size={14} />
            </button>
          </div>

          {/* Messages Stream */}
          <div ref={streamRef} style={{ padding: 14, overflowY: 'auto', flex: 1, display: 'grid', gap: 10 }}>
            {messages.map((m, idx) => (
              <div
                key={idx}
                style={{
                  justifySelf: m.role === 'user' ? 'end' : 'stretch',
                  maxWidth: m.role === 'user' ? '85%' : '100%',
                  background: m.role === 'user' ? 'var(--indigo)' : 'var(--bg-subtle)',
                  color: m.role === 'user' ? 'var(--btn-primary-ink, #FFFFFF)' : 'var(--ink-primary)',
                  padding: '10px 12px',
                  borderRadius: 12,
                  fontSize: 12.5,
                  lineHeight: 1.55,
                  border: m.role === 'teri' ? '1px solid var(--border-hairline)' : 'none',
                }}
              >
                {m.role === 'teri' && (m.learned_verified || m.intent_label) && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5, marginBottom: 6 }}>
                    {m.learned_verified && (
                      <span className="pill pill-emerald" style={{ fontSize: 10, padding: '2px 8px' }}>
                        Learned &amp; Verified ✓
                      </span>
                    )}
                    {m.intent_label && (
                      <span className="pill pill-indigo" style={{ fontSize: 10, padding: '2px 8px' }}>
                        ⚡ {m.intent_label}{m.latency_ms ? ` • ${m.latency_ms}ms` : ''}
                      </span>
                    )}
                  </div>
                )}

                <div>{m.text}</div>

                {m.mini_preview && (
                  <div className="card card-sm" style={{ marginTop: 8, padding: 10, background: 'var(--bg-surface)', overflow: 'hidden' }}>
                    {m.mini_preview.visual_image && (
                      <div style={{ height: 104, borderRadius: 8, overflow: 'hidden', marginBottom: 8, border: '1px solid var(--border-hairline)', background: 'linear-gradient(135deg, #1E1B4B, #065F46)' }}>
                        <img
                          src={`${getApiBase()}${m.mini_preview.visual_image}`}
                          alt={`${m.mini_preview.sector_label} live preview`}
                          onError={(e) => {
                            (e.currentTarget as HTMLImageElement).style.display = 'none';
                          }}
                          style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
                        />
                      </div>
                    )}
                    <div className="eyebrow" style={{ marginBottom: 4 }}>
                      <Sparkles size={11} /> Instant {m.mini_preview.sector_label} Blueprint
                    </div>
                    <div style={{ fontSize: 11.5, color: 'var(--ink-secondary)', marginBottom: 4 }}>
                      <strong>Stages:</strong> {m.mini_preview.stages.join(' -> ')}
                    </div>
                    <div style={{ fontSize: 11.5, color: 'var(--emerald)' }}>
                      <strong>{m.mini_preview.bot_name}:</strong> {m.mini_preview.sample_reply}
                    </div>
                  </div>
                )}

                {m.data_preview?.type === 'analyst_bi' && Array.isArray(m.data_preview.rows) && (
                  <div className="card card-sm" style={{ marginTop: 8, padding: 10, background: 'var(--bg-surface)', display: 'grid', gap: 4 }}>
                    {m.data_preview.rows.map((r: any) => (
                      <div key={String(r.label)} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11.5 }}>
                        <span>{r.label}</span>
                        <strong className="mono">{Number(r.metric_value || 0).toLocaleString('en-IN')}</strong>
                      </div>
                    ))}
                  </div>
                )}

                {m.data_preview?.type === 'qr_ready' && (
                  <div style={{ marginTop: 8 }}>
                    <a
                      href={`${getApiBase()}/api/v1/documents/qr-pamphlet/png`}
                      className="btn btn-primary btn-sm"
                      target="_blank"
                      rel="noreferrer"
                    >
                      <CheckCircle2 size={12} /> Open QR PNG Flyer
                    </a>
                  </div>
                )}

                {m.action_chips && m.action_chips.length > 0 && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 9 }}>
                    {m.action_chips.map((chip) => (
                      <button
                        key={chip.id}
                        type="button"
                        className="btn btn-secondary btn-sm"
                        style={{ padding: '4px 9px', fontSize: 11 }}
                        onClick={() => runChipAction(chip.id)}
                      >
                        <Zap size={11} /> {chip.label}
                      </button>
                    ))}
                  </div>
                )}

                {/* Self-Learning Feedback Row */}
                {m.role === 'teri' && m.question_for && (
                  <div style={{ marginTop: 8, paddingTop: 7, borderTop: '1px solid var(--border-hairline)', display: 'grid', gap: 6 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        style={{ padding: '3px 8px', fontSize: 10.5 }}
                        onClick={() => submitFeedback(idx, 'helpful')}
                        disabled={busy}
                      >
                        <ThumbsUp size={10} /> Helpful
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        style={{ padding: '3px 8px', fontSize: 10.5 }}
                        onClick={() => {
                          setTeachingIdx(teachingIdx === idx ? null : idx);
                          setTeachDraft(m.text);
                        }}
                        disabled={busy}
                      >
                        <Pencil size={10} /> Teach Teri
                      </button>
                    </div>
                    {teachingIdx === idx && (
                      <div style={{ display: 'grid', gap: 6 }}>
                        <textarea
                          aria-label="Teach Teri verified answer"
                          className="textarea"
                          rows={2}
                          style={{ fontSize: 11.5, padding: '6px 8px' }}
                          value={teachDraft}
                          onChange={(e) => setTeachDraft(e.target.value)}
                        />
                        <div style={{ display: 'flex', gap: 6 }}>
                          <button
                            type="button"
                            className="btn btn-primary btn-sm"
                            style={{ padding: '4px 9px', fontSize: 11 }}
                            onClick={() => submitFeedback(idx, 'teach', teachDraft)}
                            disabled={busy || !teachDraft.trim()}
                          >
                            Save &amp; Verify
                          </button>
                          <button
                            type="button"
                            className="btn btn-secondary btn-sm"
                            style={{ padding: '4px 9px', fontSize: 11 }}
                            onClick={() => setTeachingIdx(null)}
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
            {busy && (
              <div
                style={{
                  justifySelf: 'start',
                  background: 'var(--bg-subtle)',
                  border: '1px solid var(--border-hairline)',
                  padding: '8px 12px',
                  borderRadius: 12,
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 8,
                  fontSize: 12,
                  color: 'var(--ink-muted)',
                }}
              >
                <div className="typing-dots" aria-hidden="true">
                  <span />
                  <span />
                  <span />
                </div>
                <span>Teri™ is thinking…</span>
              </div>
            )}
          </div>

          {/* Quick Suggestion Pills */}
          <div style={{ padding: '8px 12px', borderTop: '1px solid var(--border-hairline)', display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {quickPrompts.map((qp) => (
              <button
                key={qp}
                type="button"
                className="btn btn-secondary btn-sm"
                style={{ fontSize: 11, padding: '4px 9px', flexShrink: 0 }}
                onClick={() => sendQuestion(qp)}
              >
                {qp}
              </button>
            ))}
          </div>

          {errorBanner && (
            <div style={{ padding: '4px 12px', fontSize: 11, color: 'var(--rose)' }}>
              {errorBanner}
            </div>
          )}

          {/* Input + Escalate to Human Support */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendQuestion();
            }}
            style={{ padding: 10, borderTop: '1px solid var(--border-hairline)', display: 'grid', gap: 8, background: 'var(--bg-surface)' }}
          >
            <div style={{ display: 'flex', gap: 7 }}>
              <input
                aria-label="Ask Profibuis Teri"
                className="input"
                style={{ padding: '7px 10px', fontSize: 12.5 }}
                placeholder={mode === 'public' ? 'Ask about pricing, privacy, or your industry...' : 'Ask BI question, diagnose, or request ticket action...'}
                value={input}
                onChange={(e) => setInput(e.target.value)}
              />
              <button type="submit" className="btn btn-primary btn-sm" disabled={busy} aria-label="Send to Teri">
                <Send size={13} />
              </button>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
              <span style={{ fontSize: 10.5, color: 'var(--ink-muted)', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                <ShieldCheck size={11} color="var(--emerald)" /> Profibuis Aegis™ Guarded
              </span>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                style={{ fontSize: 11, padding: '4px 9px' }}
                onClick={() => runChipAction('escalate_human')}
              >
                <Headphones size={11} /> Escalate to Human Support
              </button>
            </div>
          </form>
        </section>
      )}

      {/* Floating Mascot Launcher Pill */}
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-label="Toggle Profibuis Teri Assistant"
        className="card-hover teri-launcher"
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: 9,
          padding: '9px 14px',
          borderRadius: 999,
          border: '1px solid var(--border-strong)',
          background: 'var(--bg-surface)',
          color: 'var(--ink-primary)',
          boxShadow: 'var(--shadow-md)',
          cursor: 'pointer',
          fontWeight: 700,
          fontSize: 13,
        }}
      >
        <TeriMascot size={30} active />
        <span className="teri-launcher-label">Ask Teri™</span>
        <span className="pill-dot" style={{ background: 'var(--emerald)' }} />
      </button>
    </div>
  );
}
