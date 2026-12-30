export function getApiBase(): string {
  const configured = (process.env.NEXT_PUBLIC_API_BASE || '').trim().replace(/\/+$/, '');
  if (configured) {
    return configured;
  }
  if (typeof window !== 'undefined') {
    if (window.location.port === '3000') {
      return 'http://127.0.0.1:8000';
    }
    return '';
  }
  return 'http://127.0.0.1:8000';
}

export async function apiFetch<T = any>(path: string, options: RequestInit = {}): Promise<T> {
  const base = getApiBase();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> || {}),
  };
  if (typeof window !== 'undefined') {
    const method = (options.method || 'GET').toUpperCase();
    const csrf = window.localStorage.getItem('profibuis_csrf') || '';
    if (!['GET', 'HEAD', 'OPTIONS'].includes(method) && csrf && !headers['X-CSRF-Token']) {
      headers['X-CSRF-Token'] = csrf;
    }
  }
  const res = await fetch(`${base}${path}`, {
    credentials: 'include',
    ...options,
    headers,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `Request failed (${res.status})`);
  }
  const contentType = res.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    const data = await res.json();
    if (typeof window !== 'undefined') {
      if (path.includes('/auth/login') && typeof data?.csrf_token === 'string') {
        window.localStorage.setItem('profibuis_csrf', data.csrf_token);
      }
      if (path.includes('/auth/logout')) {
        window.localStorage.removeItem('profibuis_csrf');
      }
    }
    return data;
  }
  return (await res.text()) as unknown as T;
}

export function formatMoney(amount: number, currency: string): string {
  const map: Record<string, { sym: string; locale: string }> = {
    INR: { sym: '₹', locale: 'en-IN' },
    USD: { sym: '$', locale: 'en-US' },
    EUR: { sym: '€', locale: 'de-DE' },
    GBP: { sym: '£', locale: 'en-GB' },
    AED: { sym: 'AED ', locale: 'en-AE' },
  };
  const cfg = map[currency] || map.USD;
  return `${cfg.sym}${Math.round(amount).toLocaleString(cfg.locale)}`;
}
