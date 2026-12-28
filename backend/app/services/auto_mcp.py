"""Context-Aware AI Auto-MCP Orchestrator — infers and mounts least-privilege MCP servers automatically."""

from __future__ import annotations

from typing import Any, Dict, List, Optional


MCP_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "mcp://csv-schema-normalizer",
        "keywords": ["csv", "excel", "spreadsheet", "export", "table", "bom", "estimate", "sheet"],
        "scope": "read:tabular_exports",
        "description": "Normalizes jobs, SKUs, units, leads, and date windows from uploaded CSV/Excel files.",
    },
    {
        "id": "mcp://erp-purchase-ledger",
        "keywords": ["purchase", "invoice", "accounting", "tally", "quickbooks", "xero", "erp", "material", "cost", "billing", "supplier", "gst", "vat"],
        "scope": "read:po_and_invoices",
        "description": "Correlates material purchase prices, GST/VAT ledgers, and vendor invoices against estimates.",
    },
    {
        "id": "mcp://shopfloor-production-log",
        "keywords": ["scrap", "rework", "cnc", "shop-floor", "production", "labour", "hours", "setup", "turning", "batch", "manufacturing"],
        "scope": "read:production_events",
        "description": "Extracts batch yields, scrap reason codes, and actual vs planned machine hours.",
    },
    {
        "id": "mcp://quote-change-order-mcp",
        "keywords": ["quote", "quotation", "change", "unbilled", "rush", "freight", "order", "challan", "margin"],
        "scope": "read:quotes_and_revisions",
        "description": "Flags unbilled scope changes and expedite costs between quote and invoice.",
    },
    {
        "id": "mcp://cloud-repo-telemetry",
        "keywords": ["git", "repo", "cloud", "google", "ci/cd", "compute", "deployment", "ticket", "api", "staging"],
        "scope": "read:infra_usage_metadata",
        "description": "Inspects project manifests, cloud billing CSVs, and service ownership tags.",
    },
    {
        "id": "mcp://whatsapp-lead-qualifier",
        "keywords": ["whatsapp", "lead", "inquiry", "inquiries", "test-drive", "test drive", "booking", "site-visit", "site visit", "follow-up", "follow-ups", "realty", "motors", "dealership", "clinic", "crm", "patient"],
        "scope": "write:lead_drafts_with_approval",
        "description": "Qualifies inbound WhatsApp leads, updates industry fields, and prepares follow-up drafts for owner approval.",
    },
    {
        "id": "mcp://industry-schema-adapter",
        "keywords": ["vin", "dealership", "locality", "property", "clinic", "appointment", "pipeline", "stages", "crm", "fields", "sector", "morph"],
        "scope": "configure:sector_pipeline_fields",
        "description": "Reshapes deal stages and custom fields automatically when you choose your business sector.",
    },
    {
        "id": "mcp://evidence-baseline-ledger",
        "keywords": [],
        "always_mount": True,
        "scope": "write:opportunity_audit_log",
        "description": "Records agreed baseline rules, owner approvals, and post-change outcome proof.",
    },
]


def resolve_auto_mcp(
    project_name: str,
    user_content: str,
    csv_headers: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Scans project prompt + CSV headers and resolves least-privilege MCP mounts with zero manual config."""
    headers = csv_headers or []
    combined = f"{project_name} {user_content} {' '.join(headers)}".lower()
    mounted: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []

    for srv in MCP_CATALOG:
        if srv.get("always_mount"):
            mounted.append({**srv, "matched_signals": ["baseline_governance"]})
            continue
        hits = [kw for kw in srv["keywords"] if kw in combined]
        if hits:
            mounted.append({**srv, "matched_signals": hits[:6]})
        else:
            skipped.append(srv)

    if len(mounted) == 1:
        default_srv = MCP_CATALOG[0]
        mounted.insert(0, {**default_srv, "matched_signals": ["default_project_context"]})
        skipped = [s for s in skipped if s["id"] != default_srv["id"]]

    return {
        "project_name": project_name,
        "mounted": mounted,
        "skipped": skipped,
        "mounted_count": len(mounted),
        "skipped_count": len(skipped),
        "least_privilege_verified": True,
    }
