"""Pure-Python <1s document generator: PDF & WhatsApp PNG QR pamphlets + GST/VAT PDF invoices."""

from __future__ import annotations

import io
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import qrcode
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from backend.core.brand import get_brand_config
from ..config import SUPPORTED_CURRENCIES
from ..security import assert_brand_safe


def _make_qr_image(url: str, box_size: int = 8) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr.make_image(fill_color="#0F172A", back_color="#FFFFFF").convert("RGB")


def generate_qr_pamphlet_png(
    business_name: str,
    sector_label: str,
    headline: str,
    booking_url: str,
    highlights: Optional[List[str]] = None,
) -> bytes:
    """Renders a crisp WhatsApp-ready PNG QR pamphlet in <1s with brand-safe copy."""
    assert_brand_safe(f"{business_name} {sector_label} {headline} {' '.join(highlights or [])}")

    width, height = 900, 1120
    img = Image.new("RGB", (width, height), "#FAFAFC")
    draw = ImageDraw.Draw(img)

    brand = get_brand_config()
    # Top Royal Indigo header bar
    draw.rectangle([0, 0, width, 150], fill="#4F46E5")
    font_lg = ImageFont.load_default(size=32)
    font_md = ImageFont.load_default(size=22)
    font_sm = ImageFont.load_default(size=18)

    draw.text((48, 34), f"{brand.name} • {sector_label}", fill="#E0E7FF", font=font_sm)
    draw.text((48, 68), business_name[:38], fill="#FFFFFF", font=font_lg)

    # Main elevated card
    draw.rounded_rectangle([40, 180, width - 40, height - 48], radius=24, fill="#FFFFFF", outline="#E2E8F0", width=2)
    draw.text((72, 218), headline[:58], fill="#0F172A", font=font_md)
    draw.text((72, 256), brand.category, fill="#4F46E5", font=font_sm)

    # QR code centered
    qr_img = _make_qr_image(booking_url, box_size=10).resize((360, 360))
    img.paste(qr_img, ((width - 360) // 2, 310))
    draw.rounded_rectangle(
        [((width - 376) // 2), 302, ((width + 376) // 2), 678],
        radius=16,
        outline="#4F46E5",
        width=3,
    )

    draw.text((190, 700), "Scan with WhatsApp or Phone Camera to Book Instantly", fill="#059669", font=font_sm)

    bullets = highlights or [
        "Sub-2s 24/7 WhatsApp Qualification & Slot Booking",
        "Zero Per-Seat Penalty • Evidence-Backed Quotes",
        f"Instant 60-Second Sector Architect Inside {brand.name}",
    ]
    y = 760
    for item in bullets[:4]:
        draw.rounded_rectangle([72, y, width - 72, y + 54], radius=12, fill="#F8FAFC", outline="#E2E8F0", width=1)
        draw.text((92, y + 16), f"✓  {item[:64]}", fill="#0F172A", font=font_sm)
        y += 68

    draw.text((72, height - 86), f"Powered by {brand.name} • {booking_url[:56]}", fill="#64748B", font=font_sm)

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def generate_qr_pamphlet_pdf(
    business_name: str,
    sector_label: str,
    headline: str,
    booking_url: str,
    highlights: Optional[List[str]] = None,
) -> bytes:
    """Renders a print-ready A4 PDF QR pamphlet in <1s using reportlab + qrcode."""
    assert_brand_safe(f"{business_name} {sector_label} {headline} {' '.join(highlights or [])}")

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    brand = get_brand_config()
    # Sunlit background & Royal Indigo header
    c.setFillColor(colors.HexColor("#FAFAFC"))
    c.rect(0, 0, w, h, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#4F46E5"))
    c.rect(0, h - 46 * mm, w, 46 * mm, fill=1, stroke=0)

    c.setFillColor(colors.HexColor("#E0E7FF"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, h - 16 * mm, f"{brand.name} — {brand.category.upper()}")
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(20 * mm, h - 29 * mm, business_name[:44])
    c.setFont("Helvetica", 12)
    c.drawString(20 * mm, h - 38 * mm, f"Sector Workspace: {sector_label}")

    # Elevated card
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#E2E8F0"))
    c.roundRect(18 * mm, 24 * mm, w - 36 * mm, h - 82 * mm, 6 * mm, fill=1, stroke=1)

    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(w / 2, h - 68 * mm, headline[:62])

    qr_img = _make_qr_image(booking_url, box_size=9)
    qr_buf = io.BytesIO()
    qr_img.save(qr_buf, format="PNG")
    qr_buf.seek(0)
    c.drawImage(ImageReader(qr_buf), (w - 72 * mm) / 2, h - 150 * mm, width=72 * mm, height=72 * mm)

    c.setFillColor(colors.HexColor("#059669"))
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(w / 2, h - 160 * mm, "Scan to Book Slot / Connect Instantly on WhatsApp")

    bullets = highlights or [
        "60-Second Industry Adaptation & Automated Follow-Ups",
        "Evidence-Backed Quotes with 0% Price Hallucination",
        "2-Hour Human Takeover & DPDP/GDPR Compliance Built-In",
    ]
    y = h - 180 * mm
    c.setFont("Helvetica", 11)
    for item in bullets[:4]:
        c.setFillColor(colors.HexColor("#F8FAFC"))
        c.setStrokeColor(colors.HexColor("#E2E8F0"))
        c.roundRect(26 * mm, y - 4 * mm, w - 52 * mm, 13 * mm, 2 * mm, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0F172A"))
        c.drawString(32 * mm, y + 1 * mm, f"✓  {item[:72]}")
        y -= 17 * mm

    c.setFillColor(colors.HexColor("#64748B"))
    c.setFont("Helvetica", 9)
    c.drawCentredString(w / 2, 32 * mm, f"Live URL: {booking_url}  •  Generated by {brand.name}")
    c.showPage()
    c.save()
    return buf.getvalue()


def generate_gst_vat_invoice_pdf(invoice: Dict[str, Any]) -> bytes:
    """Generates a compliant GST/VAT PDF invoice in <1s using reportlab."""
    brand = get_brand_config()
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    currency = str(invoice.get("currency", "INR"))
    sym = str(SUPPORTED_CURRENCIES.get(currency, {}).get("symbol", currency))
    tax_label = str(SUPPORTED_CURRENCIES.get(currency, {}).get("tax_label", "Tax"))

    # Header
    c.setFillColor(colors.HexColor("#4F46E5"))
    c.rect(0, h - 38 * mm, w, 38 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(20 * mm, h - 18 * mm, f"{brand.name} TAX INVOICE")
    c.setFont("Helvetica", 10)
    c.drawString(20 * mm, h - 27 * mm, brand.category)
    c.drawRightString(w - 20 * mm, h - 18 * mm, f"Invoice #: {invoice.get('invoice_number', 'AOS-INV')}")
    c.drawRightString(
        w - 20 * mm,
        h - 27 * mm,
        f"Date: {str(invoice.get('created_at', datetime.now(timezone.utc).isoformat()))[:10]}",
    )

    # Bill To & Seller
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, h - 54 * mm, "Billed To:")
    c.setFont("Helvetica", 11)
    c.drawString(20 * mm, h - 61 * mm, str(invoice.get("customer_name", "Pilot Partner")))
    tax_id = str(invoice.get("customer_tax_id", "") or "Registered Business")
    c.drawString(20 * mm, h - 68 * mm, f"GSTIN / VAT ID: {tax_id}")

    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(w - 20 * mm, h - 54 * mm, "Payment Status:")
    c.setFillColor(colors.HexColor("#059669") if invoice.get("payment_status") == "paid" else colors.HexColor("#F97316"))
    c.drawRightString(w - 20 * mm, h - 61 * mm, str(invoice.get("payment_status", "pending")).upper())
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 10)
    c.drawRightString(w - 20 * mm, h - 68 * mm, f"Provider: {invoice.get('payment_provider', 'Razorpay/UPI')}")

    # Line items table
    y = h - 92 * mm
    c.setFillColor(colors.HexColor("#F1F5F9"))
    c.rect(20 * mm, y, w - 40 * mm, 10 * mm, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0F172A"))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(24 * mm, y + 3.2 * mm, "Plan / Description")
    c.drawRightString(w - 24 * mm, y + 3.2 * mm, f"Amount ({currency})")

    y -= 12 * mm
    c.setFont("Helvetica", 11)
    c.drawString(24 * mm, y, f"{brand.name} Plan: {invoice.get('tier_name', invoice.get('tier_id'))}")
    c.drawRightString(w - 24 * mm, y, f"{sym}{float(invoice.get('subtotal', 0)):,.2f}")

    credit = float(invoice.get("trial_credit_applied", 0) or 0)
    if credit > 0:
        y -= 9 * mm
        c.setFillColor(colors.HexColor("#059669"))
        c.drawString(24 * mm, y, "100% Live Pilot Trial Credit Applied")
        c.drawRightString(w - 24 * mm, y, f"-{sym}{credit:,.2f}")

    y -= 9 * mm
    c.setFillColor(colors.HexColor("#0F172A"))
    c.drawString(24 * mm, y, tax_label)
    c.drawRightString(w - 24 * mm, y, f"{sym}{float(invoice.get('tax_amount', 0)):,.2f}")

    y -= 14 * mm
    c.setStrokeColor(colors.HexColor("#CBD5E1"))
    c.line(20 * mm, y + 6 * mm, w - 20 * mm, y + 6 * mm)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(24 * mm, y, "Total Payable")
    c.drawRightString(w - 24 * mm, y, f"{sym}{float(invoice.get('total_amount', 0)):,.2f}")

    c.setFillColor(colors.HexColor("#64748B"))
    c.setFont("Helvetica", 9)
    c.drawString(
        20 * mm,
        24 * mm,
        f"Fixed Global Pricing • Zero Per-Seat Traps • Generated by {brand.name} Tax & Billing Ledger",
    )
    c.showPage()
    c.save()
    return buf.getvalue()
