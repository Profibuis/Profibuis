export interface BrandConfig {
  name: string;
  shortMark: string;
  category: string;
  tagline: string;
  invoicePrefix: string;
  domain: string;
  supportEmail: string;
  primaryAccent: string;
  bookingBaseUrl: string;
  founders: Array<{
    name: string;
    initials: string;
    title: string;
    focus: string;
  }>;
}

export const DEFAULT_BRAND_CONFIG: BrandConfig = {
  name: 'Profibuis',
  shortMark: 'P',
  category: 'Autonomous Business Operating System',
  tagline: 'Profibuis — The Autonomous Business Operating System That Moves Your Business Forward.',
  invoicePrefix: 'PRF-',
  domain: 'profibuis.com',
  supportEmail: 'support@profibuis.com',
  primaryAccent: '#4F46E5',
  bookingBaseUrl: 'https://profibuis.com/book',
  founders: [
    {
      name: 'Ashwin G',
      initials: 'AG',
      title: 'Founder, Chairman & CEO',
      focus: 'Overall company vision, customer discovery, commercial pricing standards, and verified operational outcomes.',
    },
    {
      name: 'Karthick V',
      initials: 'KV',
      title: 'Co-Founder, Executive Director & Managerial HR',
      focus: 'Executive operations, organizational governance, managerial human resources, and delivery accountability.',
    },
  ],
};

const STORAGE_KEY = 'profibuis_brand_config_v1';

export function getBrandConfig(): BrandConfig {
  if (typeof window === 'undefined') return DEFAULT_BRAND_CONFIG;
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_BRAND_CONFIG;
    const parsed = JSON.parse(raw);
    return {
      ...DEFAULT_BRAND_CONFIG,
      ...parsed,
      founders: DEFAULT_BRAND_CONFIG.founders,
    };
  } catch {
    return DEFAULT_BRAND_CONFIG;
  }
}

export function setBrandConfigLocal(next: Partial<BrandConfig>): BrandConfig {
  const merged: BrandConfig = {
    ...DEFAULT_BRAND_CONFIG,
    ...getBrandConfig(),
    ...next,
    founders: DEFAULT_BRAND_CONFIG.founders,
  };
  if (typeof window !== 'undefined') {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(merged));
    window.dispatchEvent(new CustomEvent('profibuis:brand-updated', { detail: merged }));
  }
  return merged;
}
