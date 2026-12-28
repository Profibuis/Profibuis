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
    const token = window.localStorage.getItem('valueos_token');
    if (token && !headers.Authorization) {
      headers.Authorization = `Bearer ${token}`;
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
    return res.json();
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
