'use client';

import React, { useState } from 'react';

const PHOTO_AVATARS: Record<string, string> = {
  morph: '/images/char-strategist.jpg',
  scout: '/images/char-commander.jpg',
  concierge: '/images/teri-avatar.jpg',
  studio: '/images/char-studio.jpg',
  command: '/images/agent-leader.jpg',
  pulse: '/images/char-pulse.jpg',
  aegis: '/images/char-architect.jpg',
  ledger: '/images/char-ledger.jpg',
  bridge: '/images/char-bridge.jpg',
  retain: '/images/char-retain.jpg',
  analyst: '/images/char-analyst.jpg',
  sandbox: '/images/char-sandbox.jpg',
};

export function normalizeAgentKey(raw: string): string {
  const s = (raw || '').toLowerCase();
  for (const k of [
    'morph',
    'scout',
    'concierge',
    'studio',
    'command',
    'pulse',
    'aegis',
    'ledger',
    'bridge',
    'retain',
    'analyst',
    'sandbox',
  ]) {
    if (s.includes(k)) return k;
  }
  return 'morph';
}

export function AgentUniqueAvatar({
  agentKey,
  name,
  color,
  size = 48,
  active = false,
  glyph,
}: {
  agentKey: string;
  name: string;
  color: string;
  size?: number;
  active?: boolean;
  glyph?: string;
}) {
  const [imgBroken, setImgBroken] = useState(false);
  const key = normalizeAgentKey(agentKey);
  const photo = PHOTO_AVATARS[key] || '/images/char-strategist.jpg';
  const badgeSize = Math.max(15, Math.round(size * 0.34));
  const initials = (name || key).slice(0, 2).toUpperCase();

  return (
    <span
      aria-hidden="true"
      className={`ring-agent-svg ${active ? 'is-active ring-char-active' : ''}`}
      style={{
        position: 'relative',
        width: size,
        height: size,
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        borderRadius: '50%',
        padding: 2.5,
        background: active ? `linear-gradient(135deg, ${color}, var(--emerald))` : color,
        boxShadow: active ? `0 0 0 5px color-mix(in srgb, ${color} 28%, transparent)` : 'var(--shadow-ambient)',
        transition: 'transform 0.32s var(--ease-architectural), box-shadow 0.32s ease',
        transform: active ? 'scale(1.12)' : 'scale(1)',
        flexShrink: 0,
      }}
    >
      {active && (
        <span
          className="ring-orbit-halo"
          style={{
            position: 'absolute',
            inset: -5,
            borderRadius: '50%',
            border: `2px dashed ${color}`,
            opacity: 0.78,
            pointerEvents: 'none',
          }}
        />
      )}

      {!imgBroken ? (
        <img
          src={photo}
          alt={name}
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
        <svg viewBox="0 0 64 64" style={{ width: '100%', height: '100%', borderRadius: '50%', display: 'block' }}>
          <circle cx="32" cy="32" r="32" fill={color} />
          <text x="32" y="39" textAnchor="middle" fill="#FFFFFF" fontSize="22" fontWeight="700" fontFamily="Inter, sans-serif">
            {initials}
          </text>
        </svg>
      )}

      {glyph && (
        <span
          style={{
            position: 'absolute',
            right: -2,
            bottom: -2,
            width: badgeSize,
            height: badgeSize,
            borderRadius: '50%',
            background: color,
            border: '2px solid var(--bg-surface)',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <svg width={Math.round(badgeSize * 0.56)} height={Math.round(badgeSize * 0.56)} viewBox="0 0 24 24" fill="none">
            <path d={glyph} stroke="#FFFFFF" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </span>
      )}
    </span>
  );
}
