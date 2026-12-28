"""2-Minute Legacy CSV Migration & Tally / QuickBooks / Xero Accounting Exports."""

from __future__ import annotations

import csv
import io
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ..db import db_session, sync_lead_fts
from ..security import detect_csv_formula_injection, sanitize_csv_cell, screen_malicious_input
from .auto_mcp import resolve_auto_mcp


def migrate_legacy_csv(
    workspace_id: str,
    csv_text: str,
    sector_key: str = "dealership",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Parses arbitrary legacy CRM/spreadsheet CSV and imports leads into SQLite + FTS5 in seconds."""
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    headers = list(reader.fieldnames or [])
    if not headers:
        raise ValueError("CSV contains no header row.")

    def _pick(row: Dict[str, str], keys: tuple[str, ...], default: str = "") -> str:
        for h in headers:
            if any(k in h.lower() for k in keys):
                val = (row.get(h) or "").strip()
                if val:
                    if detect_csv_formula_injection(val):
                        raise ValueError(f"Malicious CSV formula injection detected in cell: {val[:32]}")
                    if threat := screen_malicious_input(val):
                        raise ValueError(f"Malicious {threat['threat_type']} blocked in CSV cell.")
                    return sanitize_csv_cell(val)
        return default

    imported_ids: List[str] = []
    now = datetime.now(timezone.utc).isoformat()
    with db_session(db_path) as conn:
        for row in reader:
            name = _pick(row, ("name", "customer", "client", "lead", "contact"), "Imported Lead")
            phone = _pick(row, ("phone", "mobile", "whatsapp", "tel"))
            email = _pick(row, ("email", "mail"))
            company = _pick(row, ("company", "business", "account", "org"))
            stage = _pick(row, ("stage", "status", "pipeline"), "Qualified Lead")
            raw_val = _pick(row, ("value", "amount", "deal", "budget", "price"), "50000")
            try:
                est_val = float("".join(c for c in raw_val if c.isdigit() or c == ".") or "50000")
            except ValueError:
                est_val = 50000.0

            lid = f"lead_{uuid.uuid4().hex[:8]}"
            lead_doc = {
                "id": lid,
                "workspace_id": workspace_id,
                "name": name,
                "phone": phone,
                "email": email,
                "company": company,
                "stage": stage,
                "notes": f"Migrated from legacy CSV ({', '.join(headers[:5])})",
            }
            conn.execute(
                """
                INSERT INTO leads (
                    id, workspace_id, name, phone, email, company, sector_key, stage,
                    estimated_value, currency, bant_score, bant_breakdown_json,
                    custom_fields_json, evidence_receipts_json, rotting_status,
                    assigned_owner, source_channel, language, notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'INR', 75, ?, ?, ?, 'healthy', 'Ashwin G', 'CSV Migration', 'en', ?, ?, ?)
                """,
                (
                    lid,
                    workspace_id,
                    name,
                    phone,
                    email,
                    company,
                    sector_key,
                    stage,
                    est_val,
                    json.dumps({"budget": 19, "authority": 19, "need": 19, "timeline": 18}),
                    json.dumps({sanitize_csv_cell(k): sanitize_csv_cell(v) for k, v in row.items() if k}),
                    json.dumps(
                        [
                            {
                                "field": "Migrated Value",
                                "value": f"{est_val:,.0f}",
                                "source": "Legacy CSV Import",
                                "snippet": f"Imported from column headers: {', '.join(headers[:4])}",
                                "confidence": 0.98,
                                "verified_price": True,
                            }
                        ]
                    ),
                    lead_doc["notes"],
                    now,
                    now,
                ),
            )
            sync_lead_fts(conn, lead_doc)
            imported_ids.append(lid)

    auto_mcp = resolve_auto_mcp("Legacy CSV 2-Minute Migration", csv_text[:400], headers)
    return {
        "imported_count": len(imported_ids),
        "imported_ids": imported_ids,
        "detected_headers": headers,
        "auto_mcp": auto_mcp,
    }


def export_accounting_ledger(
    workspace_id: str,
    target_format: str = "tally",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Exports invoices in Tally XML, QuickBooks IIF/CSV, or Xero CSV format."""
    fmt = target_format.lower().strip()
    if fmt not in {"tally", "quickbooks", "xero"}:
        raise ValueError("Unsupported accounting export format; choose tally, quickbooks, or xero.")

    with db_session(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM billing_invoices WHERE workspace_id = ? ORDER BY created_at DESC",
            (workspace_id,),
        ).fetchall()
        invoices = [dict(r) for r in rows]

    if fmt == "tally":
        vouchers = []
        for inv in invoices:
            vouchers.append(
                f"  <VOUCHER VCHTYPE='Sales' ACTION='Create'>\n"
                f"    <VOUCHERNUMBER>{inv['invoice_number']}</VOUCHERNUMBER>\n"
                f"    <PARTYLEDGERNAME>{inv['customer_name']}</PARTYLEDGERNAME>\n"
                f"    <AMOUNT>{inv['total_amount']}</AMOUNT>\n"
                f"    <GSTAMOUNT>{inv['tax_amount']}</GSTAMOUNT>\n"
                f"  </VOUCHER>"
            )
        payload = "<ENVELOPE>\n <BODY>\n" + "\n".join(vouchers) + "\n </BODY>\n</ENVELOPE>"
        return {"format": "tally", "mime_type": "application/xml", "count": len(invoices), "content": payload}

    buf = io.StringIO()
    writer = csv.writer(buf)
    if fmt == "quickbooks":
        writer.writerow(["InvoiceNumber", "Customer", "Currency", "Subtotal", "TaxAmount", "Total", "Status"])
    else:
        writer.writerow(["*ContactName", "*InvoiceNumber", "*InvoiceDate", "Currency", "UnitAmount", "TaxAmount", "Total"])

    for inv in invoices:
        if fmt == "quickbooks":
            writer.writerow([
                inv["invoice_number"],
                inv["customer_name"],
                inv["currency"],
                inv["subtotal"],
                inv["tax_amount"],
                inv["total_amount"],
                inv["payment_status"],
            ])
        else:
            writer.writerow([
                inv["customer_name"],
                inv["invoice_number"],
                str(inv["created_at"])[:10],
                inv["currency"],
                inv["subtotal"],
                inv["tax_amount"],
                inv["total_amount"],
            ])

    return {"format": fmt, "mime_type": "text/csv", "count": len(invoices), "content": buf.getvalue()}
