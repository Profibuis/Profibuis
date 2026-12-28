import type { Metadata, Viewport } from 'next';
import { DEFAULT_BRAND_CONFIG } from '@/config/brand';
import './globals.css';

export const metadata: Metadata = {
  title: `${DEFAULT_BRAND_CONFIG.name} — ${DEFAULT_BRAND_CONFIG.category}`,
  description: 'Profibuis: the AI CRM that moves your business forward. 16 native modules, flat workspace pricing, and human-approved automation.',
  applicationName: DEFAULT_BRAND_CONFIG.name,
  openGraph: {
    title: `${DEFAULT_BRAND_CONFIG.name} — ${DEFAULT_BRAND_CONFIG.category}`,
    description: 'Profibuis: the AI CRM that moves your business forward.',
    siteName: DEFAULT_BRAND_CONFIG.name,
    type: 'website',
  },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: '#07081F',
};

const THEME_INIT_SCRIPT = `(function(){try{var t=localStorage.getItem('profibuis_theme');if(t==='light'||t==='dark'){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();`;
const PWA_REGISTER_SCRIPT = `if(typeof window!=='undefined'&&'serviceWorker'in navigator){window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){});});}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" data-theme="dark" suppressHydrationWarning>
      <head>
        <link rel="manifest" href="/manifest.webmanifest" />
        <link rel="apple-touch-icon" href="/icon.svg" />
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
        <script dangerouslySetInnerHTML={{ __html: PWA_REGISTER_SCRIPT }} />
      </head>
      <body>{children}</body>
    </html>
  );
}
