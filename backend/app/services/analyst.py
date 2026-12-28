"""Profibuis Analyst™ (#12 Engine): Read-Only NL-to-SQL (sqlglot AST Guard), OLAP Pivot & Boardroom PDF."""

from __future__ import annotations

import io
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import sqlglot
from sqlglot import exp
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from backend.core.brand import get_brand_config
from ..db import db_session
from .orchestrator import semantic_cache

ALLOWED_TABLES = {
    "leads",
    "companies",
    "tasks",
    "billing_invoices",
    "opportunity_cases",
    "outreach_prospects",
    "workflows",
}

FORBIDDEN_AST_TYPES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.Command,
)


def validate_readonly_sql(sql_query: str) -> str:
    """Strictly validates that SQL is a single read-only SELECT statement over approved tables via sqlglot AST."""
    raw = (sql_query or "").strip()
    if not raw:
        raise ValueError("SQL query cannot be empty.")

    try:
        parsed = sqlglot.parse(raw, read="sqlite")
    except Exception as exc:
        raise ValueError(f"SQL syntax rejected by guard: {exc}") from exc

    if len(parsed) != 1 or parsed[0] is None:
        raise ValueError("Only a single read-only SELECT statement is permitted.")

    tree = parsed[0]
    if not isinstance(tree, (exp.Select, exp.Union)):
        raise ValueError("Only read-only SELECT queries are permitted by Profibuis Analyst™.")

    for node in tree.walk():
        if isinstance(node, FORBIDDEN_AST_TYPES) or isinstance(node, exp.Into):
            raise ValueError(f"Mutating SQL operation '{type(node).__name__}' blocked by Zero-Trust AST Guard.")
        if isinstance(node, exp.Table):
            tname = (node.name or "").strip().lower()
            if tname and tname not in ALLOWED_TABLES:
                raise ValueError(f"Table '{tname}' is outside read-only analytics scope.")

    return raw


def validate_tenant_scoped_sql(sql_query: str) -> str:
    """AST-verifies that a SELECT query enforces `workspace_id = ?` in its WHERE clause."""
    raw = validate_readonly_sql(sql_query)
    tree = sqlglot.parse_one(raw, read="sqlite")
    has_ws_filter = False
    for where_node in tree.find_all(exp.Where):
        for eq in where_node.find_all(exp.EQ):
            cols = [c.name.lower() for c in eq.find_all(exp.Column) if c.name]
            has_placeholder = any(isinstance(n, exp.Placeholder) for n in eq.walk())
            if "workspace_id" in cols and has_placeholder:
                has_ws_filter = True
                break
        if has_ws_filter:
            break
    if not has_ws_filter:
        raise ValueError("Custom read-only query must filter by workspace_id = ? in AST WHERE clause.")
    return raw


def translate_nl_to_sql(question: str) -> Dict[str, str]:
    """Maps natural-language executive BI questions cleanly to workspace-scoped SQLite SELECT queries."""
    lower = (question or "").lower()
    if any(k in lower for k in ("owner", "rep", "leaderboard", "team", "salesperson")):
        return {
            "title": "Pipeline & BANT Score by Assigned Owner",
            "sql": (
                "SELECT assigned_owner AS label, COUNT(*) AS count_val, "
                "ROUND(SUM(estimated_value), 2) AS metric_value, "
                "ROUND(AVG(bant_score), 1) AS secondary_metric "
                "FROM leads WHERE workspace_id = ? GROUP BY assigned_owner ORDER BY metric_value DESC"
            ),
            "metric_label": "Pipeline (INR)",
        }
    if any(k in lower for k in ("compan", "account", "city", "industry", "firm")):
        return {
            "title": "Company Accounts by Industry & Potential",
            "sql": (
                "SELECT name || ' (' || city || ')' AS label, 1 AS count_val, "
                "ROUND(annual_potential, 2) AS metric_value, 0 AS secondary_metric "
                "FROM companies WHERE workspace_id = ? ORDER BY metric_value DESC"
            ),
            "metric_label": "Annual Potential (INR)",
        }
    if any(k in lower for k in ("task", "follow", "priority", "todo")):
        return {
            "title": "Automated Follow-Up Tasks by Priority",
            "sql": (
                "SELECT priority || ' (' || status || ')' AS label, COUNT(*) AS count_val, "
                "COUNT(*) AS metric_value, 0 AS secondary_metric "
                "FROM tasks WHERE workspace_id = ? GROUP BY priority, status ORDER BY count_val DESC"
            ),
            "metric_label": "Tasks Count",
        }
    if any(k in lower for k in ("sector", "industry breakdown")):
        return {
            "title": "Pipeline Value by Sector Segment",
            "sql": (
                "SELECT sector_key AS label, COUNT(*) AS count_val, "
                "ROUND(SUM(estimated_value), 2) AS metric_value, "
                "ROUND(AVG(bant_score), 1) AS secondary_metric "
                "FROM leads WHERE workspace_id = ? GROUP BY sector_key ORDER BY metric_value DESC"
            ),
            "metric_label": "Pipeline (INR)",
        }
    if any(k in lower for k in ("rotting", "stalled", "decay", "risk", "stuck", "idle")):
        return {
            "title": "Deals at Risk (Rotting / Stalled Exposure)",
            "sql": (
                "SELECT name || ' (' || assigned_owner || ')' AS label, 1 AS count_val, "
                "ROUND(estimated_value, 2) AS metric_value, bant_score AS secondary_metric "
                "FROM leads WHERE workspace_id = ? AND rotting_status = 'warning' ORDER BY estimated_value DESC"
            ),
            "metric_label": "At-Risk Value (INR)",
        }
    if any(k in lower for k in ("forecast", "weighted", "probability", "win rate", "expected")):
        return {
            "title": "Weighted Revenue Forecast by BANT Tier",
            "sql": (
                "SELECT CASE WHEN bant_score >= 85 THEN 'High-Confidence (ICP 85+)' "
                "WHEN bant_score >= 70 THEN 'Qualified (70-84)' ELSE 'Early Nurture (<70)' END AS label, "
                "COUNT(*) AS count_val, "
                "ROUND(SUM(estimated_value * (CASE WHEN bant_score >= 85 THEN 0.72 WHEN bant_score >= 70 THEN 0.42 ELSE 0.18 END)), 2) AS metric_value, "
                "ROUND(AVG(bant_score), 1) AS secondary_metric "
                "FROM leads WHERE workspace_id = ? GROUP BY label ORDER BY metric_value DESC"
            ),
            "metric_label": "Weighted Forecast (INR)",
        }
    if any(k in lower for k in ("invoice", "billing", "payment", "gst", "vat", "collected", "hitl", "approval")):
        return {
            "title": "Billing Invoices & HITL Approval Ledger",
            "sql": (
                "SELECT approval_status || ' (' || currency || ')' AS label, COUNT(*) AS count_val, "
                "ROUND(SUM(total_amount), 2) AS metric_value, 0 AS secondary_metric "
                "FROM billing_invoices WHERE workspace_id = ? GROUP BY approval_status, currency ORDER BY metric_value DESC"
            ),
            "metric_label": "Billed Amount",
        }
    if any(k in lower for k in ("outreach", "scout", "prospect", "campaign", "touch")):
        return {
            "title": "Scout™ Prospect Outreach & ICP Funnel",
            "sql": (
                "SELECT stage AS label, COUNT(*) AS count_val, "
                "ROUND(AVG(icp_score), 1) AS metric_value, SUM(touch_count) AS secondary_metric "
                "FROM outreach_prospects WHERE workspace_id = ? GROUP BY stage ORDER BY count_val DESC"
            ),
            "metric_label": "Avg ICP Score",
        }

    return {
        "title": "Verified Pipeline Value by Stage",
        "sql": (
            "SELECT stage AS label, COUNT(*) AS count_val, "
            "ROUND(SUM(estimated_value), 2) AS metric_value, "
            "ROUND(AVG(bant_score), 1) AS secondary_metric "
            "FROM leads WHERE workspace_id = ? GROUP BY stage ORDER BY metric_value DESC"
        ),
        "metric_label": "Pipeline (INR)",
    }


def run_nl_to_sql(
    workspace_id: str,
    question: str,
    custom_sql: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    if custom_sql:
        cache_hit = semantic_cache.get("bi_sql_ast", workspace_id, f"raw:{custom_sql}")
        if cache_hit is not None:
            query_meta, validated_sql, ast_cached = cache_hit, cache_hit["sql"], True
        else:
            validated_sql = validate_tenant_scoped_sql(custom_sql)
            query_meta = {"title": "Custom Read-Only SQL Insight", "sql": validated_sql, "metric_label": "Value"}
            semantic_cache.set("bi_sql_ast", workspace_id, f"raw:{custom_sql}", query_meta)
            ast_cached = False
        params: tuple[Any, ...] = (workspace_id,)
    else:
        cache_hit = semantic_cache.get("bi_nl_plan", workspace_id, question)
        if cache_hit is not None:
            query_meta = cache_hit
            validated_sql = query_meta["sql"]
            ast_cached = True
        else:
            query_meta = translate_nl_to_sql(question)
            validated_sql = validate_tenant_scoped_sql(query_meta["sql"])
            semantic_cache.set("bi_nl_plan", workspace_id, question, query_meta)
            ast_cached = False
        params = (workspace_id,)

    with db_session(db_path) as conn:
        rows = [dict(r) for r in conn.execute(validated_sql, params).fetchall()]

    return {
        "engine": "Profibuis Analyst™",
        "question": question,
        "title": query_meta["title"],
        "metric_label": query_meta["metric_label"],
        "validated_sql": validated_sql,
        "ast_verified": True,
        "cached_plan": ast_cached,
        "row_count": len(rows),
        "rows": rows,
    }


def get_olap_pivot(workspace_id: str, db_path: Optional[str] = None) -> Dict[str, Any]:
    with db_session(db_path) as conn:
        leads = [dict(r) for r in conn.execute("SELECT * FROM leads WHERE workspace_id = ?", (workspace_id,)).fetchall()]
        companies = [dict(r) for r in conn.execute("SELECT * FROM companies WHERE workspace_id = ?", (workspace_id,)).fetchall()]
        tasks = [dict(r) for r in conn.execute("SELECT * FROM tasks WHERE workspace_id = ?", (workspace_id,)).fetchall()]

    pivot_cells: List[Dict[str, Any]] = []
    buckets: Dict[tuple[str, str], Dict[str, Any]] = {}
    for l in leads:
        key = (str(l.get("stage") or "Unknown"), str(l.get("assigned_owner") or "Unassigned"))
        cell = buckets.setdefault(key, {"stage": key[0], "owner": key[1], "deals": 0, "value": 0.0, "avg_bant": 0.0})
        cell["deals"] += 1
        cell["value"] += float(l.get("estimated_value") or 0)
        cell["avg_bant"] += int(l.get("bant_score") or 0)

    for cell in buckets.values():
        cell["avg_bant"] = round(cell["avg_bant"] / max(1, cell["deals"]), 1)
        pivot_cells.append(cell)

    weighted_forecast = 0.0
    revenue_at_risk = 0.0
    high_intent_deals = 0
    for l in leads:
        val = float(l.get("estimated_value") or 0)
        bant = int(l.get("bant_score") or 0)
        weight = 0.72 if bant >= 85 else (0.42 if bant >= 70 else 0.18)
        weighted_forecast += val * weight
        if l.get("rotting_status") == "warning":
            revenue_at_risk += val
        if bant >= 85:
            high_intent_deals += 1

    return {
        "engine": "Profibuis Analyst™",
        "total_pipeline_value": sum(float(l.get("estimated_value") or 0) for l in leads),
        "weighted_forecast_value": round(weighted_forecast, 2),
        "revenue_at_risk": round(revenue_at_risk, 2),
        "high_intent_deals": high_intent_deals,
        "total_deals": len(leads),
        "total_companies": len(companies),
        "open_tasks": sum(1 for t in tasks if t.get("status") == "open"),
        "pivot_stage_x_owner": sorted(pivot_cells, key=lambda x: x["value"], reverse=True),
        "by_sector": run_nl_to_sql(workspace_id, "sector breakdown", db_path=db_path)["rows"],
    }


def generate_boardroom_pdf(workspace_id: str, db_path: Optional[str] = None) -> bytes:
    """Generates a clean executive Boardroom BI PDF report in <1s via reportlab."""
    brand = get_brand_config()
    olap = get_olap_pivot(workspace_id, db_path=db_path)
    stage_res = run_nl_to_sql(workspace_id, "pipeline value by stage", db_path=db_path)

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    c.setFillColor(colors.HexColor("#4F46E5"))
    c.rect(0, h - 38 * mm, w, 38 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 19)
    c.drawString(20 * mm, h - 18 * mm, f"{brand.name.upper()} BOARDROOM BI REPORT")
    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, h - 27 * mm, f"{brand.category} • Generated by Profibuis Analyst™")
    c.drawRightString(w - 20 * mm, h - 18 * mm, datetime.now(timezone.utc).strftime("%Y-%m-%d UTC"))

    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(20 * mm, h - 54 * mm, "Executive Summary (Verified Live Database)")
    c.setFont("Helvetica", 11)
    c.drawString(20 * mm, h - 63 * mm, f"Active Pipeline Value: INR {olap['total_pipeline_value']:,.0f} ({olap['total_deals']} deals)  |  Weighted Forecast: INR {olap['weighted_forecast_value']:,.0f}")
    c.drawString(20 * mm, h - 71 * mm, f"Revenue at Risk: INR {olap['revenue_at_risk']:,.0f}  |  ICP 85+ Deals: {olap['high_intent_deals']}  |  Companies: {olap['total_companies']}  |  Open Tasks: {olap['open_tasks']}")

    y = h - 90 * mm
    c.setFillColor(colors.HexColor("#F1F5F9"))
    c.rect(20 * mm, y, w - 40 * mm, 9 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(24 * mm, y + 2.8 * mm, "Pipeline Stage")
    c.drawRightString(w - 60 * mm, y + 2.8 * mm, "Deals")
    c.drawRightString(w - 24 * mm, y + 2.8 * mm, "Value (INR)")

    y -= 10 * mm
    c.setFont("Helvetica", 10.5)
    for row in stage_res["rows"]:
        c.drawString(24 * mm, y, str(row.get("label", "")))
        c.drawRightString(w - 60 * mm, y, str(row.get("count_val", 0)))
        c.drawRightString(w - 24 * mm, y, f"{float(row.get('metric_value', 0)):,.0f}")
        y -= 8.5 * mm

    y -= 8 * mm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20 * mm, y, "OLAP Cross-Tab (Stage x Owner)")
    y -= 9 * mm
    c.setFont("Helvetica", 10)
    for cell in olap["pivot_stage_x_owner"][:8]:
        c.drawString(24 * mm, y, f"{cell['stage']}  |  Owner: {cell['owner']}  |  BANT {cell['avg_bant']}/100")
        c.drawRightString(w - 24 * mm, y, f"INR {cell['value']:,.0f}")
        y -= 7.5 * mm

    c.setFillColor(colors.HexColor("#64748B"))
    c.setFont("Helvetica", 9)
    c.drawString(20 * mm, 20 * mm, f"{brand.name} • Ashwin G (Founder, Chairman & CEO) & Karthick V (Co-Founder, ED & Managerial HR)")
    c.showPage()
    c.save()
    return buf.getvalue()
