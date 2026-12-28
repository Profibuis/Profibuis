'use client';

import React, { useEffect, useState } from 'react';
import { BrandConfig, DEFAULT_BRAND_CONFIG, getBrandConfig } from '@/config/brand';

export function useBrand(): BrandConfig {
  const [brand, setBrand] = useState<BrandConfig>(DEFAULT_BRAND_CONFIG);

  useEffect(() => {
    setBrand(getBrandConfig());
    const handler = (e: Event) => {
      const detail = (e as CustomEvent<BrandConfig>).detail;
      if (detail) setBrand(detail);
      else setBrand(getBrandConfig());
    };
    window.addEventListener('profibuis:brand-updated', handler);
    return () => window.removeEventListener('profibuis:brand-updated', handler);
  }, []);

  return brand;
}

/**
 * Profibuis mark: one continuous "P" stroke that never closes its loop (always moving forward),
 * plus the mint dot, the next step the AI has already prepared.
 */
export function ProfibuisMark({ size = 32, title }: { size?: number; title?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 48 48"
      role={title ? 'img' : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
      style={{ flexShrink: 0, display: 'block' }}
    >
      <rect width="48" height="48" rx="13" style={{ fill: 'var(--logo-tile)' }} />
      <path
        d="M17 35V13h9.5a7.5 7.5 0 0 1 0 15H22"
        fill="none"
        style={{ stroke: 'var(--logo-stroke)' }}
        strokeWidth={size <= 20 ? 6.5 : 4.6}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {size > 20 && <circle cx="32.5" cy="34.5" r="3.4" style={{ fill: 'var(--logo-dot)' }} />}
    </svg>
  );
}

export function BrandLogo({ size = 32, showName = true }: { size?: number; showName?: boolean }) {
  const brand = useBrand();
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: Math.round(size * 0.3) }}>
      <ProfibuisMark size={size} title={showName ? undefined : brand.name} />
      {showName && (
        <span
          style={{
            fontFamily: 'var(--font-display)',
            fontWeight: 800,
            fontSize: size <= 30 ? 16 : 19,
            letterSpacing: '-0.04em',
            color: 'var(--ink-primary)',
          }}
        >
          {brand.name}
        </span>
      )}
    </span>
  );
}
