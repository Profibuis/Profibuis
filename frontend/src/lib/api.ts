export class ApiError extends Error {
  readonly status: number;
  readonly code?: string;

  constructor(status: number, message: string, code?: string) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }
}

export function getApiBase(): string {
  if (typeof window !== 'undefined') {
    const hostname = window.location.hostname.toLowerCase();
    // Production browsers always use the same-origin Cloudflare Worker proxy.
    // This keeps HttpOnly/CSRF cookies on the public host and prevents stale
    // NEXT_PUBLIC_API_BASE values from bypassing the Worker.
    if (hostname === 'profibuis.com' || hostname === 'www.profibuis.com') return '';
  }

  const configured = (process.env.NEXT_PUBLIC_API_BASE || '').trim().replace(/\/+$/, '');
  if (configured) return configured;
  if (typeof window !== 'undefined') {
    if (window.location.port === '3000') {
      const host = ['localhost', '127.0.0.1'].includes(window.location.hostname)
        ? window.location.hostname
        : '127.0.0.1';
      return `http://${host}:8000`;
    }
    return '';
  }
  return 'http://127.0.0.1:8000';
}

export function getCsrfToken(): string {
  if (typeof document === 'undefined') return '';
  const prefix = 'valueos_csrf=';
  const item = document.cookie.split(';').map((part) => part.trim()).find((part) => part.startsWith(prefix));
  if (!item) return '';
  try { return decodeURIComponent(item.slice(prefix.length)); }
  catch { return ''; }
}

function buildHeaders(options: RequestInit): Headers {
  const headers = new Headers(options.headers);
  const isFormData = typeof FormData !== 'undefined' && options.body instanceof FormData;
  if (!isFormData && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  headers.set('Accept', headers.get('Accept') || 'application/json');
  const method = (options.method || 'GET').toUpperCase();
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method) && !headers.has('X-CSRF-Token')) {
    const csrf = getCsrfToken();
    if (csrf) headers.set('X-CSRF-Token', csrf);
  }
  return headers;
}

async function readError(response: Response): Promise<ApiError> {
  const raw = await response.text().catch(() => '');
  let message = '';
  let code: string | undefined;
  if (raw) {
    try {
      const parsed = JSON.parse(raw);
      const detail = parsed?.detail ?? parsed?.message;
      message = typeof detail === 'string' ? detail : '';
      code = typeof parsed?.code === 'string' ? parsed.code : undefined;
    } catch {
      message = raw;
    }
  }
  if (!message) {
    message = response.status === 401
      ? 'Your session has expired. Please sign in again.'
      : response.status === 403
        ? 'You do not have permission to perform this action.'
        : response.status === 404
          ? 'The requested item could not be found.'
          : response.status >= 500
            ? 'Profibuis is temporarily unable to complete this request. Please try again.'
            : 'The request could not be completed.';
  }
  return new ApiError(response.status, message, code);
}

async function sendRequest(base: string, path: string, options: RequestInit): Promise<Response> {
  return fetch(`${base}${path}`, {
    ...options,
    credentials: options.credentials || 'include',
    headers: buildHeaders(options),
  });
}

export async function apiFetch<T = any>(path: string, options: RequestInit = {}): Promise<T> {
  const base = getApiBase();
  let response = await sendRequest(base, path, options);
  const isSessionEndpoint = /\/auth\/(login|refresh|logout)(?:[/?]|$)/i.test(path);
  const isStreamBody = typeof ReadableStream !== 'undefined' && options.body instanceof ReadableStream;

  // Access cookies are short-lived by design. Refresh once before surfacing an expired session.
  if (response.status === 401 && !isSessionEndpoint && !isStreamBody) {
    const refreshed = await fetch(`${base}/api/v1/auth/refresh`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        Accept: 'application/json',
        ...(getCsrfToken() ? { 'X-CSRF-Token': getCsrfToken() } : {}),
      },
    }).catch(() => null);
    if (refreshed?.ok) {
      response = await sendRequest(base, path, options);
    }
  }

  if (!response.ok) throw await readError(response);
  if (response.status === 204) return undefined as T;
  const contentType = response.headers.get('content-type') || '';
  if (contentType.includes('application/json')) return response.json();
  return (await response.text()) as unknown as T;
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
