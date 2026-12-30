import type { Metadata, Viewport } from 'next';
import { DEFAULT_BRAND_CONFIG } from '@/config/brand';
import './globals.css';

export const metadata: Metadata = {
  metadataBase: new URL('https://profibuis.com'),
  title: {
    default: 'Profibuis — Autonomous AI CRM & Business Operating System',
    template: '%s | Profibuis',
  },
  description:
    'Profibuis brings customer records, pipeline, team workflows, AI assistance and human approvals into one adaptable workspace. 18 connected workspace modules, 12 specialist AI agents, flat workspace pricing, and human approval before invoices are sent.',
  applicationName: DEFAULT_BRAND_CONFIG.name,
  keywords: ['Profibuis', 'Profibuis CRM', 'Profibuis AI', 'AI CRM', 'Autonomous Business Operating System'],
  alternates: {
    canonical: '/',
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
    },
  },
  openGraph: {
    title: 'Profibuis — Autonomous AI CRM & Business Operating System',
    description: 'Profibuis: the AI CRM that moves your business forward.',
    url: 'https://profibuis.com',
    siteName: DEFAULT_BRAND_CONFIG.name,
    locale: 'en_IN',
    type: 'website',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Profibuis — Autonomous AI CRM & Business Operating System',
    description: 'Profibuis: the AI CRM that moves your business forward.',
  },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: '#07081F',
};

const STRUCTURED_DATA = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'Organization',
      name: 'Profibuis',
      url: 'https://profibuis.com',
      email: 'support@profibuis.com',
      logo: 'https://profibuis.com/icon.svg',
      founder: [
        { '@type': 'Person', name: 'Ashwin G' },
        { '@type': 'Person', name: 'Karthick V' },
      ],
      sameAs: ['https://github.com/Profibuis/Profibuis'],
    },
    {
      '@type': 'WebSite',
      name: 'Profibuis',
      url: 'https://profibuis.com',
      description: 'Profibuis: the AI CRM that moves your business forward.',
    },
  ],
};

const THEME_INIT_SCRIPT = `(function(){try{var t=localStorage.getItem('profibuis_theme');if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();`;
const PWA_REGISTER_SCRIPT = `if(typeof window!=='undefined'&&'serviceWorker'in navigator){window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){});});}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" data-theme="dark" suppressHydrationWarning>
      <head>
        <link rel="manifest" href="/manifest.webmanifest" />
        <link rel="apple-touch-icon" href="/icon.svg" />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(STRUCTURED_DATA) }}
        />
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
        <script dangerouslySetInnerHTML={{ __html: PWA_REGISTER_SCRIPT }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
