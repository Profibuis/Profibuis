interface Env {
  PROFIBUIS_API_ORIGIN?: string;
}

interface PagesProxyContext {
  request: Request;
  env: Env;
}

const ALLOWED_METHODS = "GET, HEAD, POST, PUT, PATCH, DELETE, OPTIONS";

export const onRequest = async ({ request, env }: PagesProxyContext): Promise<Response> => {
  const method = request.method.toUpperCase();
  if (!ALLOWED_METHODS.split(", ").includes(method)) {
    return new Response(JSON.stringify({ detail: "HTTP method is not supported by the API proxy." }), {
      status: 405,
      headers: { "Content-Type": "application/json", Allow: ALLOWED_METHODS, "Cache-Control": "no-store" },
    });
  }

  const configuredOrigin = (env.PROFIBUIS_API_ORIGIN || "").trim();
  if (!configuredOrigin) {
    return new Response(JSON.stringify({
      detail: "API origin is not configured. Set PROFIBUIS_API_ORIGIN in Cloudflare Pages environment variables.",
      code: "api_origin_missing",
    }), {
      status: 503,
      headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
    });
  }

  let apiOrigin: URL;
  try {
    apiOrigin = new URL(configuredOrigin);
  } catch {
    return new Response(JSON.stringify({ detail: "PROFIBUIS_API_ORIGIN must be a valid absolute URL." }), {
      status: 500,
      headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
    });
  }

  if (apiOrigin.protocol !== "https:" && apiOrigin.hostname !== "localhost" && apiOrigin.hostname !== "127.0.0.1") {
    return new Response(JSON.stringify({ detail: "The production API origin must use HTTPS." }), {
      status: 500,
      headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
    });
  }

  const incoming = new URL(request.url);
  const target = new URL(incoming.pathname + incoming.search, apiOrigin.origin);
  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.set("X-Forwarded-Host", incoming.host);
  headers.set("X-Forwarded-Proto", incoming.protocol.slice(0, -1));

  try {
    // Preserve the verb and request body for POST/PUT/PATCH/DELETE calls.
    // The browser API payloads are JSON/CSV and bounded by the backend request limits.
    const init: RequestInit = { method, headers, redirect: "manual" };
    if (method !== "GET" && method !== "HEAD") {
      init.body = await request.arrayBuffer();
    }
    return await fetch(target.toString(), init);
  } catch {
    return new Response(JSON.stringify({ detail: "Profibuis API is temporarily unreachable.", code: "api_upstream_unavailable" }), {
      status: 502,
      headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
    });
  }
};
