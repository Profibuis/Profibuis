"""Static frontend-to-FastAPI route parity and CORS regression tests."""
from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from backend.app.main import app

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOTS = (ROOT / "frontend" / "src", ROOT / "flutter_web" / "lib")
HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"}
CALL_NAMES = (
    "apiFetch", "fetch",
    "http.get", "http.post", "http.put", "http.patch", "http.delete",
)


def _call_body(source: str, open_paren: int) -> str:
    depth = 0
    quote = None
    escaped = False
    for index in range(open_paren, len(source)):
        char = source[index]
        if quote:
            if escaped:
                escaped = False
            elif char == chr(92):
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in ("'", '"', chr(96)):
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return source[open_paren + 1:index]
    return source[open_paren + 1:]


def _api_paths_from_call(body: str) -> list[str]:
    # Find the first argument, preserving only its string literals.
    depth = 0
    quote = None
    escaped = False
    end_arg = len(body)
    for index, char in enumerate(body):
        if quote:
            if escaped:
                escaped = False
            elif char == chr(92):
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in ("'", '"', chr(96)):
            quote = char
        elif char in "([{":
            depth += 1
        elif char in ")]}":
            depth = max(0, depth - 1)
        elif char == "," and depth == 0:
            end_arg = index
            break
    argument = body[:end_arg]

    segments = []
    index = 0
    while index < len(argument):
        char = argument[index]
        if char not in ("'", '"', chr(96)):
            index += 1
            continue
        quote = char
        start = index + 1
        index += 1
        escaped = False
        while index < len(argument):
            current = argument[index]
            if escaped:
                escaped = False
            elif current == chr(92):
                escaped = True
            elif current == quote:
                break
            index += 1
        segments.append((argument[start:index], start - 1, index + 1))
        index += 1

    api_segments = [
        (literal, literal.find("/api/v1"), literal_start, literal_end)
        for literal, literal_start, literal_end in segments
        if "/api/v1" in literal
    ]
    if not api_segments:
        return []

    def clean(value: str) -> str:
        value = value.split("?", 1)[0].split("#", 1)[0].rstrip("/")
        dollar = chr(36)
        while dollar + "{" in value:
            opening = value.find(dollar + "{")
            closing = value.find("}", opening + 2)
            if closing < 0:
                break
            value = value[:opening] + "route-param" + value[closing + 1:]
        if dollar in value:
            opening = value.find(dollar)
            closing = opening + 1
            while closing < len(value) and (value[closing].isalnum() or value[closing] == "_"):
                closing += 1
            value = value[:opening] + "route-param" + value[closing:]
        if "://" in value:
            value = urlsplit(value).path
            path_index = value.find("/api/v1")
            value = value[path_index:] if path_index >= 0 else ""
        return value.rstrip("/") or "/api/v1"

    # A conditional URL (for example approve ? A : B) contains multiple complete
    # API literals. Each branch is tested independently.
    if len(api_segments) > 1:
        return sorted({clean(literal[path_index:]) for literal, path_index, _, _ in api_segments})

    # Otherwise reconstruct one concatenated path so + lead.id + '/stage'
    # becomes /api/v1/leads/route-param/stage.
    literal, path_index, first_start, first_end = api_segments[0]
    candidate = literal[path_index:]
    previous_end = first_end
    for next_literal, next_start, next_end in [
        (text, a, b) for text, a, b in segments if a >= first_start and b > first_end
    ]:
        expression = argument[previous_end:next_start]
        if any(ch.isalnum() or ch in "._$" for ch in expression):
            candidate += "route-param"
        candidate += next_literal
        previous_end = next_end
    return [clean(candidate)]

def _method_for_call(name: str, body: str) -> str:
    if name.startswith("http."):
        return name.split(".", 1)[1].upper()
    marker = "method"
    index = body.find(marker)
    if index >= 0:
        tail = body[index + len(marker):]
        colon = tail.find(":")
        if colon >= 0:
            tail = tail[colon + 1:].lstrip()
            if tail and tail[0] in ("'", '"'):
                end = tail.find(tail[0], 1)
                if end > 1:
                    return tail[1:end].upper()
    return "GET"


def _frontend_api_calls() -> list[tuple[str, str, str]]:
    calls: list[tuple[str, str, str]] = []
    for root in SOURCE_ROOTS:
        if not root.exists():
            continue
        for file_path in sorted(root.rglob("*")):
            if file_path.suffix not in {".ts", ".tsx", ".dart"}:
                continue
            source = file_path.read_text(encoding="utf-8")
            for name in CALL_NAMES:
                position = 0
                while True:
                    call_at = source.find(name, position)
                    if call_at < 0:
                        break
                    open_paren = source.find("(", call_at + len(name), call_at + len(name) + 80)
                    if open_paren < 0:
                        position = call_at + len(name)
                        continue
                    body = _call_body(source, open_paren)
                    # Do not double-count the generic fetch() substring inside apiFetch().
                    if name == "fetch" and source[max(0, call_at - 3):call_at] == "api":
                        position = open_paren + len(body) + 2
                        continue
                    for path in _api_paths_from_call(body):
                        calls.append((_method_for_call(name, body), path, str(file_path.relative_to(ROOT))))
                    position = open_paren + len(body) + 2
    return calls


def _path_template_matches(template: str, actual: str) -> bool:
    template_parts = template.rstrip("/").split("/")
    actual_parts = actual.rstrip("/").split("/")
    index = 0
    for index, part in enumerate(template_parts):
        if part.startswith("{") and part.endswith("}"):
            if part.endswith(":path}"):
                return len(actual_parts) > index and bool("/".join(actual_parts[index:]))
            if len(actual_parts) <= index or not actual_parts[index]:
                return False
            continue
        if len(actual_parts) <= index or actual_parts[index] != part:
            return False
    return len(template_parts) == len(actual_parts)


def _route_matches(path: str, method: str) -> bool:
    # OpenAPI is generated from the exact FastAPI route table used by runtime requests.
    # Comparing that contract avoids relying on internal Starlette regex objects.
    openapi_paths = app.openapi().get("paths", {})
    for template, operations in openapi_paths.items():
        if method.lower() not in operations:
            continue
        if _path_template_matches(template, path):
            return True
        normalized = path.rstrip("/") or "/"
        if _path_template_matches(template, normalized + "/"):
            return True
    return False

def test_every_frontend_api_call_has_a_fastapi_method_and_path() -> None:
    calls = _frontend_api_calls()
    assert calls, "No frontend API callsites were discovered; route parity scan is not running."
    missing = [
        f"{method} {path} ({file_path})"
        for method, path, file_path in calls
        if not _route_matches(path, method)
    ]
    unique_calls = sorted({(method, path) for method, path, _ in calls})
    print(
        f"API_ROUTE_PARITY scanned_calls={len(calls)} "
        f"unique_method_paths={len(unique_calls)} unmatched={len(set(missing))}"
    )
    if missing:
        openapi_paths = app.openapi().get("paths", {})
        sample = [
            f"{route_path}: {','.join(method.upper() for method in operations)}"
            for route_path, operations in list(openapi_paths.items())[:50]
        ]
        print(
            "ROUTE_PARITY_DIAGNOSTICS",
            "openapi_path_count=", len(openapi_paths),
            "sample=", sample,
            "static_leads_get_match=", _route_matches("/api/v1/leads", "GET"),
        )
    assert not missing, (
        "Frontend API calls without a matching FastAPI route/method (potential 404/405):"
        + chr(10) + chr(10).join(sorted(set(missing)))
    )


def test_cors_preflight_allows_supported_http_methods() -> None:
    client = TestClient(app)
    for method in sorted(HTTP_METHODS):
        response = client.options(
            "/api/v1/leads",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": method,
                "Access-Control-Request-Headers": "authorization,content-type",
            },
        )
        assert response.status_code == 200, f"CORS preflight failed for {method}: {response.text}"
        allowed = response.headers.get("access-control-allow-methods", "").upper()
        assert method in allowed, f"CORS did not allow {method}: {allowed}"


def test_static_and_reverse_proxy_configs_do_not_serve_api_as_static_content() -> None:
    nginx = (ROOT / "nginx.conf").read_text(encoding="utf-8")
    assert "location ^~ /api/" in nginx, "nginx.conf needs an explicit /api/ proxy location."
    api_location = nginx.split("location ^~ /api/", 1)[1].split("}", 1)[0]
    assert "proxy_pass" in api_location, "nginx.conf must proxy /api/* rather than let try_files handle API methods."
    caddy = (ROOT / "deploy" / "Caddyfile").read_text(encoding="utf-8")
    assert "reverse_proxy" in caddy, "Caddy must proxy API requests without method filtering."
    pages_proxy = ROOT / "frontend" / "functions" / "api" / "[[path]].ts"
    assert pages_proxy.is_file(), "Cloudflare Pages API proxy is missing."
    firebase = (ROOT / "firebase.json").read_text(encoding="utf-8")
    assert '"public": "frontend/out"' in firebase
    next_config = (ROOT / "frontend" / "next.config.mjs").read_text(encoding="utf-8")
    assert not re.search(r"rewrites\\s*[:=][^}]*?/api/", next_config, re.DOTALL), (
        "next.config.mjs must not route API requests into the static export."
    )
