"""Global Geo-Adaptive 5-Tier Fixed-Price Billing, Instant Checkout & 3-Day Grace Guard."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from backend.core.brand import get_brand_config
from ..config import INTERNAL_TRIAL_TIER, LEGACY_TIER_ALIASES, PRICING_TIERS, SUPPORTED_CURRENCIES
from ..db import db_session


def detect_currency_from_request(country_code: Optional[str] = None, accept_language: Optional[str] = None) -> str:
    cc = (country_code or "").strip().upper()
    if cc == "IN":
        return "INR"
    if cc == "GB":
        return "GBP"
    if cc == "AE":
        return "AED"
    if cc in {"DE", "FR", "ES", "IT", "NL"}:
        return "EUR"
    if cc == "US":
        return "USD"
    lang = (accept_language or "").lower()
    if "en-in" in lang or "ta" in lang or "hi" in lang:
        return "INR"
    return "USD"


def get_pricing_catalog(currency: str = "INR") -> Dict[str, Any]:
    curr = currency.upper() if currency.upper() in SUPPORTED_CURRENCIES else "USD"
    curr_meta = SUPPORTED_CURRENCIES[curr]
    tiers_out: List[Dict[str, Any]] = []
    for tier in PRICING_TIERS:
        price = tier["prices"][curr]
        tiers_out.append(
            {
                "id": tier["id"],
                "code": tier["code"],
                "name": tier["name"],
                "billing_cycle": tier["billing_cycle"],
                "max_users": tier["max_users"],
                "price": price,
                "currency": curr,
                "symbol": curr_meta["symbol"],
                "formatted_price": f"{curr_meta['symbol']}{price:,}",
                "badge": tier["badge"],
                "highlights": tier["highlights"],
                "all_prices": tier["prices"],
            }
        )
    return {
        "currency": curr,
        "symbol": curr_meta["symbol"],
        "tax_label": curr_meta["tax_label"],
        "tax_rate": curr_meta["tax_rate"],
        "zero_negotiation_policy": True,
        "tiers": tiers_out,
    }


def get_tier_by_id(tier_id: str) -> Dict[str, Any]:
    if tier_id == "tier_0_trial":
        return INTERNAL_TRIAL_TIER
    canonical_id = LEGACY_TIER_ALIASES.get(tier_id, tier_id)
    for tier in PRICING_TIERS:
        if tier["id"] == canonical_id:
            return tier
    raise ValueError(f"Unknown tier_id: {tier_id}")


def create_checkout_session(
    workspace_id: str,
    tier_id: str,
    currency: str = "INR",
    provider: Optional[str] = None,
    customer_name: str = "Pilot Partner",
    customer_tax_id: str = "",
    apply_trial_credit: bool = True,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    tier = get_tier_by_id(tier_id)
    canonical_tier_id = str(tier["id"])
    if tier.get("billing_cycle") == "custom":
        raise ValueError("Enterprise plans require a scoped proposal and cannot be self-checked-out.")
    curr = currency.upper() if currency.upper() in SUPPORTED_CURRENCIES else "USD"
    curr_meta = SUPPORTED_CURRENCIES[curr]
    chosen_provider = provider or ("razorpay_upi" if curr == "INR" else "stripe")

    subtotal = float(tier["prices"][curr])
    credit = 0.0

    with db_session(db_path) as conn:
        ws = conn.execute("SELECT * FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
        if ws and apply_trial_credit and canonical_tier_id != "tier_0_trial":
            if curr == "INR":
                credit = min(subtotal, float(ws["trial_credit_inr"] or 0.0))
            elif curr == "USD":
                credit = min(subtotal, float(ws["trial_credit_usd"] or 0.0))
            else:
                # Proportional conversion of $19 trial credit
                credit = min(subtotal, round(19.0 * float(curr_meta["rate_from_usd"]), 2))

        net_before_tax = max(0.0, subtotal - credit)
        tax_rate = float(curr_meta["tax_rate"])
        tax_amount = round(net_before_tax * tax_rate, 2)
        total_amount = round(net_before_tax + tax_amount, 2)

        brand = get_brand_config()
        raw_prefix = (brand.invoice_prefix or "PRF-").upper()
        prefix = raw_prefix if raw_prefix.endswith("-") else f"{raw_prefix}-"
        inv_id = f"inv_{uuid.uuid4().hex[:10]}"
        inv_num = f"{prefix}{datetime.now(timezone.utc).strftime('%Y%m')}-{uuid.uuid4().hex[:5].upper()}"
        now = datetime.now(timezone.utc).isoformat()
        # Do not fabricate a placeholder checkout URL; live checkout stays disabled until a verified provider API is connected.
        checkout_url = ""
        payment_status = "disabled_pending_provider"

        conn.execute(
            """
            INSERT INTO billing_invoices (
                id, workspace_id, invoice_number, tier_id, currency, subtotal,
                tax_rate, tax_amount, total_amount, trial_credit_applied,
                payment_provider, payment_status, approval_status, checkout_url, customer_name, customer_tax_id, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inv_id,
                workspace_id,
                inv_num,
                canonical_tier_id,
                curr,
                subtotal,
                tax_rate,
                tax_amount,
                total_amount,
                credit,
                chosen_provider,
                payment_status,
                "PENDING_APPROVAL",
                checkout_url,
                customer_name,
                customer_tax_id,
                now,
            ),
        )
        conn.execute(
            """
            INSERT INTO hitl_approval_queue (id, workspace_id, entity_type, entity_id, summary, status, approved_by, created_at, updated_at)
            VALUES (?, ?, 'invoice', ?, ?, 'PENDING_APPROVAL', '', ?, ?)
            """,
            (f"hitl_{uuid.uuid4().hex[:8]}", workspace_id, inv_id, f"{inv_num} ({curr} {total_amount:,.2f}) for {customer_name}", now, now),
        )

    return {
        "invoice_id": inv_id,
        "invoice_number": inv_num,
        "tier_id": canonical_tier_id,
        "tier_name": tier["name"],
        "currency": curr,
        "symbol": curr_meta["symbol"],
        "subtotal": subtotal,
        "trial_credit_applied": credit,
        "tax_rate": tax_rate,
        "tax_amount": tax_amount,
        "total_amount": total_amount,
        "payment_provider": chosen_provider,
        "payment_status": payment_status,
        "approval_status": "PENDING_APPROVAL",
        "checkout_url": checkout_url,
        "customer_name": customer_name,
        "customer_tax_id": customer_tax_id,
        "created_at": now,
    }


def approve_invoice_hitl(
    invoice_id: str,
    workspace_id: str,
    approved_by: str = "Workspace Owner",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Transitions a PRF- invoice from PENDING_APPROVAL -> APPROVED."""
    now = datetime.now(timezone.utc).isoformat()
    with db_session(db_path) as conn:
        inv = conn.execute(
            "SELECT * FROM billing_invoices WHERE id = ? AND workspace_id = ?",
            (invoice_id, workspace_id),
        ).fetchone()
        if not inv:
            raise ValueError("Invoice not found in workspace")
        conn.execute(
            "UPDATE billing_invoices SET approval_status = 'APPROVED' WHERE id = ? AND workspace_id = ?",
            (invoice_id, workspace_id),
        )
        conn.execute(
            "UPDATE hitl_approval_queue SET status = 'APPROVED', approved_by = ?, updated_at = ? WHERE entity_type = 'invoice' AND entity_id = ? AND workspace_id = ?",
            (approved_by, now, invoice_id, workspace_id),
        )
        updated = conn.execute("SELECT * FROM billing_invoices WHERE id = ?", (invoice_id,)).fetchone()
        return dict(updated)


def send_approved_invoice_hitl(
    invoice_id: str,
    workspace_id: str,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Finalizes and sends a PRF- invoice ONLY if HITL status is APPROVED (APPROVED -> SENT)."""
    now = datetime.now(timezone.utc).isoformat()
    with db_session(db_path) as conn:
        inv = conn.execute(
            "SELECT * FROM billing_invoices WHERE id = ? AND workspace_id = ?",
            (invoice_id, workspace_id),
        ).fetchone()
        if not inv:
            raise ValueError("Invoice not found in workspace")
        if inv["approval_status"] != "APPROVED":
            raise ValueError("HITL Approval Gate: Invoice must be APPROVED before finalizing/sending.")
        conn.execute(
            "UPDATE billing_invoices SET approval_status = 'SENT' WHERE id = ? AND workspace_id = ?",
            (invoice_id, workspace_id),
        )
        conn.execute(
            "UPDATE hitl_approval_queue SET status = 'SENT', updated_at = ? WHERE entity_type = 'invoice' AND entity_id = ? AND workspace_id = ?",
            (now, invoice_id, workspace_id),
        )
        updated = conn.execute("SELECT * FROM billing_invoices WHERE id = ?", (invoice_id,)).fetchone()
        return dict(updated)


def complete_checkout_payment(
    invoice_id: str,
    workspace_id: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Marks invoice paid, upgrades workspace tier, and activates 3-day billing grace guard."""
    now_dt = datetime.now(timezone.utc)
    grace_until = (now_dt + timedelta(days=3)).isoformat()
    with db_session(db_path) as conn:
        if workspace_id:
            inv = conn.execute(
                "SELECT * FROM billing_invoices WHERE id = ? AND workspace_id = ?",
                (invoice_id, workspace_id),
            ).fetchone()
        else:
            inv = conn.execute("SELECT * FROM billing_invoices WHERE id = ?", (invoice_id,)).fetchone()
        if not inv:
            raise ValueError("Invoice not found")
        conn.execute(
            "UPDATE billing_invoices SET payment_status = 'paid', approval_status = 'SENT' WHERE id = ?",
            (invoice_id,),
        )
        conn.execute(
            "UPDATE hitl_approval_queue SET status = 'SENT', updated_at = ? WHERE entity_type = 'invoice' AND entity_id = ?",
            (now_dt.isoformat(), invoice_id),
        )
        conn.execute(
            """
            UPDATE workspaces
            SET tier_id = ?, currency = ?, grace_until = ?,
                trial_credit_inr = CASE WHEN ? != 'tier_0_trial' THEN 0 ELSE 999.0 END,
                trial_credit_usd = CASE WHEN ? != 'tier_0_trial' THEN 0 ELSE 19.0 END
            WHERE id = ?
            """,
            (
                inv["tier_id"],
                inv["currency"],
                grace_until,
                inv["tier_id"],
                inv["tier_id"],
                inv["workspace_id"],
            ),
        )
        updated = conn.execute("SELECT * FROM billing_invoices WHERE id = ?", (invoice_id,)).fetchone()
        return dict(updated)


def activate_3day_grace_guard(workspace_id: str, db_path: Optional[str] = None) -> Dict[str, Any]:
    grace_until = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    with db_session(db_path) as conn:
        conn.execute(
            "UPDATE workspaces SET grace_until = ? WHERE id = ?",
            (grace_until, workspace_id),
        )
    return {"workspace_id": workspace_id, "grace_guard_active": True, "grace_until": grace_until}
