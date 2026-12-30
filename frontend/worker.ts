interface Env {
  ASSETS: { fetch(request: Request): Promise<Response> };
  PROFIBUIS_API_ORIGIN?: string;
}

const ALLOWED_METHODS = new Set(["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]);

function jsonError(status: number, detail: string, code?: string): Response {
  return new Response(JSON.stringify({ detail, ...(code ? { code } : {}) }), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
    },
  });
}

async function proxyApi(request: Request, env: Env): Promise<Response> {
  const method = request.method.toUpperCase();
  if (!ALLOWED_METHODS.has(method)) {
    return jsonError(405, "HTTP method is not supported by the API proxy.", "method_not_allowed");
  }

  const configuredOrigin = (env.PROFIBUIS_API_ORIGIN || "").trim();
  if (!configuredOrigin) {
    return jsonError(
      503,
      "API origin is not configured. Set PROFIBUIS_API_ORIGIN in the Cloudflare Worker environment.",
      "api_origin_missing",
    );
  }

  let apiOrigin: URL;
  try {
    apiOrigin = new URL(configuredOrigin);
  } catch {
    return jsonError(500, "PROFIBUIS_API_ORIGIN must be a valid absolute URL.", "api_origin_invalid");
  }

  if (
    apiOrigin.protocol !== "https:" &&
    apiOrigin.hostname !== "localhost" &&
    apiOrigin.hostname !== "127.0.0.1"
  ) {
    return jsonError(500, "The production API origin must use HTTPS.", "api_origin_requires_https");
  }

  const incoming = new URL(request.url);
  const target = new URL(incoming.pathname + incoming.search, apiOrigin.origin);
  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.set("X-Forwarded-Host", incoming.host);
  headers.set("X-Forwarded-Proto", incoming.protocol.slice(0, -1));

  const init: RequestInit = { method, headers, redirect: "manual" };
  if (method !== "GET" && method !== "HEAD") {
    init.body = await request.arrayBuffer();
  }

  try {
    const upstream = await fetch(target.toString(), init);
    const responseHeaders = new Headers(upstream.headers);
    responseHeaders.set("Cache-Control", "no-store");
    responseHeaders.set("X-Content-Type-Options", "nosniff");
    return new Response(upstream.body, {
      status: upstream.status,
      statusText: upstream.statusText,
      headers: responseHeaders,
    });
  } catch {
    return jsonError(502, "Profibuis API is temporarily unreachable.", "api_upstream_unavailable");
  }
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.pathname === "/api" || url.pathname.startsWith("/api/")) {
      return proxyApi(request, env);
    }
    return env.ASSETS.fetch(request);
  },
} satisfies ExportedHandler<Env>;
