"""60-Second Sector Morph Engine — morphs terminology, pipelines, fields, BANT & 10-language scripts."""

from __future__ import annotations

import re
from typing import Any, Dict, List

from .nlp_normalizer import autocorrect_query


SECTOR_PRESETS: Dict[str, Dict[str, Any]] = {
    "dealership": {
        "sector_key": "dealership",
        "sector_label": "Automobile Dealership",
        "summary": "Tracks vehicle inquiries, test-drive bookings, VIN inventory, trade-ins, and sub-2s WhatsApp qualification.",
        "terminology": {
            "lead": "Vehicle Buyer",
            "deal": "Test-Drive & Booking",
            "account": "Showroom / Fleet Buyer",
            "leakage": "Missed Weekend Test Drives",
        },
        "fields": [
            "Vehicle Model & Variant",
            "VIN / Stock Number",
            "Test-Drive Date & Time",
            "Trade-In / Loan Status",
            "Budget Range",
        ],
        "stages": [
            "WhatsApp Inquiry",
            "Qualified Lead",
            "Test Drive Booked",
            "Quote Sent",
            "Closed Won",
        ],
        "bant_rules": {
            "budget": "On-road budget tier + exchange vehicle or loan pre-approval status",
            "authority": "Primary buyer or family/fleet decision maker",
            "need": "Preferred body style, fuel type, variant & delivery urgency",
            "timeline": "Test-drive slot within 7 days vs 30+ day research",
        },
        "automations": [
            "Sub-2s WhatsApp qualification with instant showroom test-drive slot link",
            "Automated 3-hour pre-visit reminder & VIN readiness alert to sales rep",
            "48-hour rotting-quote alert with owner-approved follow-up draft",
        ],
        "qr_headline": "Scan to Book Your VIP Test Drive in 30 Seconds",
        "sample_context": "Showroom inquiries for SUV/Sedan test drives, trade-in quotes, and weekend delivery slots.",
    },
    "clinic": {
        "sector_key": "clinic",
        "sector_label": "Multi-Specialty Clinic & Healthcare",
        "summary": "Automates patient appointment scheduling, doctor slot matching, pre-visit prep, and DPDP-safe care follow-ups.",
        "terminology": {
            "lead": "Patient Inquiry",
            "deal": "Consultation & Care Plan",
            "account": "Family / Corporate Wellness",
            "leakage": "No-Show Slots & Missed Follow-Ups",
        },
        "fields": [
            "Specialty / Consultation Type",
            "Preferred Doctor",
            "Appointment Slot",
            "Visit Type (New / Follow-Up)",
            "Care Follow-Up Due Date",
        ],
        "stages": [
            "Inquiry Received",
            "Triage & Slot Checked",
            "Appointment Confirmed",
            "Visit Completed",
            "Care Follow-Up",
        ],
        "bant_rules": {
            "budget": "Consultation fee transparency & insurance/cashless eligibility",
            "authority": "Patient or primary family caregiver",
            "need": "Department specialty, symptom urgency, or diagnostic package",
            "timeline": "Same-day urgent slot vs scheduled weekly consultation",
        },
        "automations": [
            "Instant WhatsApp triage answering timings, fees, and doctor availability",
            "Automated appointment reminders reducing front-desk no-shows",
            "Post-visit care check-in & review request with opt-out protection",
        ],
        "qr_headline": "Scan to Book Doctor Slot & View Clinic Timings",
        "sample_context": "Multi-specialty clinic managing OPD bookings, diagnostics, and follow-up compliance.",
    },
    "realestate": {
        "sector_key": "realestate",
        "sector_label": "Real Estate & Property Brokerage",
        "summary": "Qualifies buyer locality & budget bands, schedules site visits, and tracks post-visit negotiations.",
        "terminology": {
            "lead": "Property Seeker",
            "deal": "Site Visit & Allotment",
            "account": "Investor / Family Buyer",
            "leakage": "Cold Post-Visit Inquiries",
        },
        "fields": [
            "Preferred Locality",
            "Configuration (2BHK / Villa / Plot)",
            "Budget Band",
            "Site Visit Slot",
            "Loan Pre-Approval",
        ],
        "stages": [
            "Inbound Inquiry",
            "Requirement Checked",
            "Site Visit Scheduled",
            "Negotiation",
            "Deal Closed",
        ],
        "bant_rules": {
            "budget": "All-in ticket band + home-loan eligibility",
            "authority": "Co-owners & family sign-off readiness",
            "need": "Self-use vs rental yield, possession timeline, locality",
            "timeline": "Site visit this weekend vs 90-day horizon",
        },
        "automations": [
            "Auto-qualifies portal & WhatsApp leads by locality, BHK, and budget",
            "Books broker site-visit slots and dispatches verified floorplan brochure",
            "Flags stalled post-visit prospects for 1-click owner follow-up",
        ],
        "qr_headline": "Scan for Verified Floorplans & Instant Site Visit Booking",
        "sample_context": "Property agency handling portal leads, WhatsApp inquiries, and weekend site visits.",
    },
    "manufacturing": {
        "sector_key": "manufacturing",
        "sector_label": "Discrete Manufacturing & Job-Shop",
        "summary": "Tracks RFQ quotes, BOM material variance, scrap logs, unbilled change orders, and baseline-verified margin gains.",
        "terminology": {
            "lead": "RFQ / OEM Account",
            "deal": "Production Batch Order",
            "account": "Industrial Buyer",
            "leakage": "Material Variance & Unbilled Extras",
        },
        "fields": [
            "Job / Batch ID",
            "Material Grade & Qty",
            "Estimated vs Actual Cost",
            "Scrap / Rework Notes",
            "Delivery Deadline",
        ],
        "stages": [
            "RFQ Received",
            "Quote Issued",
            "Order Confirmed",
            "In Production",
            "Delivered & Billed",
        ],
        "bant_rules": {
            "budget": "Target unit cost, MOQ volume & raw material index terms",
            "authority": "Plant procurement & engineering QA sign-off",
            "need": "Drawing tolerance, material grade (e.g. SS-304), batch cadence",
            "timeline": "Sample PPAP lead time & monthly dispatch schedule",
        },
        "automations": [
            "Auto-mounts BOM & purchase ledger MCPs to detect material-cost variance",
            "Flags unbilled engineering change requests before shop-floor dispatch",
            "Verifies post-intervention batch margin against agreed 30-day baseline",
        ],
        "qr_headline": "Scan to Submit RFQ Drawing & Track Batch Lead Time",
        "sample_context": "CNC / sheet-metal job shop eliminating material variance and unbilled change orders.",
    },
    "coaching": {
        "sector_key": "coaching",
        "sector_label": "Coaching & Education Institute",
        "summary": "Captures student/parent inquiries, books demo classes, tracks fee installments, and boosts batch enrollment.",
        "terminology": {
            "lead": "Student / Parent Inquiry",
            "deal": "Demo Class & Enrollment",
            "account": "Guardian / Cohort",
            "leakage": "Unattended Demo Leads",
        },
        "fields": [
            "Course / Exam Track",
            "Current Grade / Batch",
            "Demo Class Slot",
            "Fee Plan / Scholarship",
            "Counselor Owner",
        ],
        "stages": [
            "Inquiry Received",
            "Counseling Done",
            "Demo Attended",
            "Fee Quote Sent",
            "Enrolled",
        ],
        "bant_rules": {
            "budget": "Annual vs installment fee preference & scholarship tier",
            "authority": "Parent / guardian decision maker",
            "need": "Target exam/skill, weekday vs weekend batch",
            "timeline": "Next cohort start date",
        },
        "automations": [
            "Instant WhatsApp syllabus & batch timing replies with demo booking link",
            "Automated pre-demo reminders and parent counselor follow-ups",
            "Fee installment GST invoice generation and renewal alerts",
        ],
        "qr_headline": "Scan to Book Free Demo Class & Download Syllabus",
        "sample_context": "Coaching institute automating student inquiries, demo bookings, and fee reminders.",
    },
}


def _build_10_language_scripts(sector_label: str, deal_term: str, lead_term: str) -> Dict[str, str]:
    from backend.core.brand import get_brand_config
    brand_name = get_brand_config().name
    return {
        "en": f"Hello! Welcome to {brand_name} ({sector_label}). Ready to confirm your {deal_term} slot and share verified details in seconds?",
        "ta": f"வணக்கம்! {sector_label} குழுவிலிருந்து பேசுகிறோம். உங்கள் {deal_term} நேரத்தை உடனே உறுதிப்படுத்தலாமா?",
        "hi": f"नमस्ते! {sector_label} में आपका स्वागत है। क्या हम अभी आपका {deal_term} स्लॉट कन्फर्म करें और सही जानकारी भेजें?",
        "ml": f"നമസ്കാരം! {sector_label}-ലേക്ക് സ്വാഗതം. നിങ്ങളുടെ {deal_term} സമയം ഇപ്പോൾ തന്നെ ബുക്ക് ചെയ്യട്ടെ?",
        "te": f"నమస్కారం! {sector_label} కు స్వాగతం. మీ {deal_term} స్లాట్ ఇప్పుడే కన్ఫర్మ్ చేయాలా?",
        "kn": f"ನಮಸ್ಕಾರ! {sector_label} ಗೆ ಸ್ವಾಗತ. ನಿಮ್ಮ {deal_term} ಸಮಯವನ್ನು ಈಗಲೇ ದೃಢೀಕರಿಸೋಣವೇ?",
        "ar": f"مرحباً بكم في {sector_label}. هل نؤكد موعد {deal_term} الخاص بكم الآن ونرسل التفاصيل المعتمدة؟",
        "es": f"¡Hola! Bienvenido a {sector_label}. ¿Confirmamos ahora tu cita de {deal_term} con detalles verificados?",
        "fr": f"Bonjour ! Bienvenue chez {sector_label}. Souhaitez-vous confirmer votre créneau de {deal_term} dès maintenant ?",
        "de": f"Guten Tag! Willkommen bei {sector_label}. Möchten Sie Ihren Termin für {deal_term} direkt bestätigen?",
    }


def _build_client_bot_profile(
    sector_key: str,
    sector_label: str,
    terminology: Dict[str, str],
    fields: List[str],
    stages: List[str],
    user_need_hint: str = "",
) -> Dict[str, Any]:
    """Generates a specialized client-facing bot persona replacing generic agents for this sector."""
    clean_short = re.sub(r"\s+", " ", re.sub(r"[^a-zA-Z0-9\s\-]", "", sector_label)).strip() or "Business"
    bot_name = f"{clean_short} Concierge Bot"
    deal_term = terminology.get("deal", "Appointment")
    lead_term = terminology.get("lead", "Inquiry")
    focus_note = f" Specialized for: {user_need_hint}." if user_need_hint else ""
    return {
        "bot_id": f"bot_{sector_key}",
        "bot_name": bot_name,
        "replaces_agent": "Generic Lead Bot -> Replaced dynamically",
        "bot_role": f"Autonomous {sector_label} Client Specialist",
        "greeting": (
            f"Hi! I am your {bot_name}.{focus_note} Tell me what you need for your {deal_term}, "
            f"your preferred date/slot, and your contact number or email—I will qualify and book it immediately."
        ),
        "qualifying_questions": [
            f"Which specific {fields[0]} or service are you looking for?",
            f"What is your target budget or {fields[-1]}?",
            f"When would you like to schedule your {deal_term}?",
        ],
        "fulfillment_capabilities": [
            f"Captures {lead_term} details & scores BANT automatically",
            f"Confirms {deal_term} slot & moves pipeline to '{stages[min(2, len(stages)-1)]}'",
            "Attaches 0%-hallucination Evidence Receipt & creates live CRM record",
        ],
    }


def _select_niche_visual(text: str) -> str:
    corrected, _ = autocorrect_query(text or "")
    lower = corrected.lower()
    if any(k in lower for k in ("nursery", "plant", "botanical", "garden", "florist", "flower", "greenhouse", "horticult", "landscap")):
        return "/images/niche-nursery.jpg"
    if any(k in lower for k in ("real estate", "realestate", "realty", "property", "broker", "apartment", "housing", "villa", "builder")):
        return "/images/niche-realestate.jpg"
    if any(k in lower for k in ("hotel", "resort", "hospitality", "homestay", "lodge", "travel", "tourism")):
        return "/images/niche-hotel.jpg"
    if any(k in lower for k in ("food", "kitchen", "restaurant", "cafe", "bakery", "catering", "tiffin", "coffee", "bistro", "dining", "sweet", "chocolate", "confection", "dessert", "patisserie", "pastry", "cake", "gelato", "ice cream", "tea")):
        return "/images/niche-food.jpg"
    if any(k in lower for k in ("salon", "spa", "fitness", "gym", "yoga", "wellness", "grooming", "beauty", "pilates", "hair")):
        return "/images/niche-salon.jpg"
    if any(k in lower for k in ("jewelry", "jewellery", "fashion", "retail", "apparel", "clothing", "garment", "bridal", "luxury jewelry")):
        return "/images/niche-retail.jpg"
    if any(k in lower for k in ("logistics", "transport", "fleet", "courier", "shipping", "cargo", "warehouse", "supply", "manufact", "cnc", "factory")):
        return "/images/niche-logistics.jpg"
    if any(k in lower for k in ("auto", "dealer", "car", "motor", "vehicle", "showroom", "ev", "bike", "garage")):
        return "/images/niche-dealership.jpg"
    if any(k in lower for k in ("clinic", "hospital", "doctor", "dental", "dentist", "pharmacy", "health", "medical", "physio", "vet", "pet", "optical")):
        return "/images/niche-clinic.jpg"
    if any(k in lower for k in ("solar", "energy", "rooftop", "epc", "power", "green", "electric", "construction", "architecture")):
        return "/images/niche-solar.jpg"
    return "/images/hero-executive.jpg"


def morph_sector(business_input: str) -> Dict[str, Any]:
    """Morphs CRM terminology, pipeline stages, fields, BANT rules, 10-language scripts & client bot in <60s."""
    raw_orig = (business_input or "").strip()
    raw, _ = autocorrect_query(raw_orig)
    lower = raw.lower()

    matched_key = None
    if any(k in lower for k in ("car", "auto", "motor", "dealer", "bike", "vehicle", "showroom", "ev")):
        matched_key = "dealership"
    elif any(k in lower for k in ("clinic", "hospital", "doctor", "dental", "dentist", "medical", "physio")):
        matched_key = "clinic"
    elif any(k in lower for k in ("real estate", "realty", "property", "broker", "villa", "apartment", "builder")):
        matched_key = "realestate"
    elif any(k in lower for k in ("manufact", "cnc", "steel", "factory", "job shop", "job-shop", "oem", "machin", "fabricat")):
        matched_key = "manufacturing"
    elif any(k in lower for k in ("coach", "academy", "institute", "school", "tuition", "edtech", "training")):
        matched_key = "coaching"

    if matched_key:
        base = dict(SECTOR_PRESETS[matched_key])
        if raw and len(raw) > 2:
            custom_title = re.sub(r"\s+", " ", raw).strip()
            if custom_title.lower() not in base["sector_label"].lower():
                base["sector_label"] = custom_title.title()
        base["scripts_10_languages"] = _build_10_language_scripts(
            base["sector_label"], base["terminology"]["deal"], base["terminology"]["lead"]
        )
        base["client_bot"] = _build_client_bot_profile(
            base["sector_key"],
            base["sector_label"],
            base["terminology"],
            base["fields"],
            base["stages"],
            user_need_hint=raw,
        )
        base["visual_image"] = _select_niche_visual(f"{matched_key} {raw}")
        base["morph_seconds"] = 1.4
        return base

    # Smart domain-adaptive synthesis for ANY custom industry/use case
    clean_label = re.sub(r"[^a-zA-Z0-9\s&/-]", "", raw).strip() or "Custom Business"
    title_label = clean_label.title()
    slug = re.sub(r"[^a-z0-9]+", "_", clean_label.lower()).strip("_") or "custom"

    deal_value_inr = 450000
    deal_value_usd = 8500
    verified_tag = "Catalog Receipt • 96% conf"
    sample_buyer_msg = f"Hi, looking for availability, timeline, and verified pricing for {title_label}."
    sample_reply_inr = f"Verified quote (₹4,50,000) & priority slot confirmed for {title_label}."
    sample_reply_usd = f"Verified quote ($8,500) & priority slot confirmed for {title_label}."

    if any(k in lower for k in ("nursery", "plant", "botanical", "garden", "florist", "flower", "greenhouse", "horticult", "landscap")):
        terminology = {"lead": "Plant & Landscape Inquiry", "deal": "Botanical Stock & Garden Order", "account": "Home / Commercial Landscape Client", "leakage": "Unfollowed Nursery & Bulk Plant Quotes"}
        fields = ["Plant / Tree Varieties", "Pot Size & Quantity", "Sunlight & Garden Space", "Delivery / Nursery Visit Slot", "Care & Fertilizer Kit"]
        stages = ["Plant Inquiry", "Stock & Varieties Checked", "Nursery Visit / Delivery Slot", "Care Quote Sent", "Order Delivered"]
        deal_value_inr, deal_value_usd = 32000, 580
        verified_tag = "Botanical Stock Receipt • 97% conf"
        sample_buyer_msg = f"Hi, do you have indoor air-purifying plants & ceramic planters in stock at {title_label}?"
        sample_reply_inr = "Fresh Monstera, Areca Palm & custom planters are in stock. Verified landscaping bundle: ₹32,000 + care guide."
        sample_reply_usd = "Fresh Monstera, Areca Palm & custom planters are in stock. Verified landscaping bundle: $580 + care guide."
    elif any(k in lower for k in ("food", "kitchen", "restaurant", "cafe", "bakery", "catering", "tiffin", "coffee", "bistro", "dining", "chocolate", "confection", "dessert", "patisserie", "pastry", "cake", "gelato", "ice cream", "tea")):
        terminology = {"lead": "Table / Order Inquiry", "deal": "Reservation & Specialty Order", "account": "Customer / Corporate Host", "leakage": "Missed Orders, Bookings & Gift Hampers"}
        fields = ["Menu / Gift Selection", "Quantity / Guest Count", "Booking / Pickup Slot", "Dietary / Customization Notes", "Branch / Delivery Area"]
        stages = ["Inquiry Received", "Menu & Quote Shared", "Order / Table Confirmed", "Advance Paid", "Served & Reviewed"]
        deal_value_inr, deal_value_usd = 65000, 1200
        verified_tag = "Menu & Order Receipt • 97% conf"
        sample_buyer_msg = f"Hi, we want to book a curated tasting & custom gift box order at {title_label} for 45 guests this Saturday."
        sample_reply_inr = "Tasting & custom order slot confirmed for Saturday 7:30 PM. Verified 45-guest package: ₹65,000 (GST-ready)."
        sample_reply_usd = "Tasting & custom order slot confirmed for Saturday 7:30 PM. Verified 45-guest package: $1,200."
    elif any(k in lower for k in ("pharmacy", "chemist", "optical", "diagnostic", "lab")):
        terminology = {"lead": "Prescription / Test Inquiry", "deal": "Care & Diagnostic Package", "account": "Patient / Family Profile", "leakage": "Unfulfilled Refills & Home Collection Slots"}
        fields = ["Prescription / Test Panel", "Home Collection vs Store", "Preferred Slot", "Doctor Referral", "Refill Cycle"]
        stages = ["Inquiry Received", "Stock / Panel Verified", "Slot Confirmed", "Dispatched / Sampled", "Refill Scheduled"]
        deal_value_inr, deal_value_usd = 14500, 260
        verified_tag = "Formulary & Lab Receipt • 98% conf"
        sample_buyer_msg = f"Hi, do you offer morning home sample collection & monthly prescription refill at {title_label}?"
        sample_reply_inr = "Morning collection slot confirmed for 8:00 AM tomorrow. Verified wellness & lab bundle: ₹14,500."
        sample_reply_usd = "Morning collection slot confirmed for 8:00 AM tomorrow. Verified wellness & lab bundle: $260."
    elif any(k in lower for k in ("photography", "photo studio", "photoshoot", "wedding", "event", "videography", "cinematography")):
        terminology = {"lead": "Event Inquiry", "deal": "Coverage & Production Package", "account": "Couple / Corporate Organizer", "leakage": "Unfollowed Date Availability Checks"}
        fields = ["Event Type & Dates", "Venue City", "Deliverables (Photo/Film)", "Crew Size", "Package Budget"]
        stages = ["Date Inquiry", "Availability Checked", "Portfolio & Quote Sent", "Retainer Paid", "Delivered"]
        deal_value_inr, deal_value_usd = 145000, 2600
        verified_tag = "Package & Date Receipt • 97% conf"
        sample_buyer_msg = f"Is your team available for a 2-day December corporate/wedding shoot with {title_label}?"
        sample_reply_inr = "Dates are open! Verified 2-day cinema + photo package: ₹1,45,000 with instant retainer link."
        sample_reply_usd = "Dates are open! Verified 2-day cinema + photo package: $2,600 with instant retainer link."
    elif any(k in lower for k in ("jewelry", "jewellery", "fashion", "apparel", "gold", "diamond", "bridal", "clothing")):
        terminology = {"lead": "VIP Styling Inquiry", "deal": "Bespoke Collection Order", "account": "Private Client", "leakage": "Unfollowed Showroom Visits"}
        fields = ["Collection / Piece Type", "Metal / Purity / Size", "Private Viewing Slot", "Occasion Date", "Budget Band"]
        stages = ["Inquiry Received", "Collection Curated", "Private Viewing Booked", "Custom Quote Sent", "Delivered"]
        deal_value_inr, deal_value_usd = 185000, 3200
        verified_tag = "Hallmark Catalog Receipt • 98% conf"
        sample_buyer_msg = f"Is the signature bridal piece at {title_label} available for a private viewing?"
        sample_reply_inr = "Private showroom viewing reserved Friday 5:30 PM. Certified piece estimate: ₹1,85,000."
        sample_reply_usd = "Private showroom viewing reserved Friday 5:30 PM. Certified piece estimate: $3,200."
    elif any(k in lower for k in ("salon", "spa", "fitness", "gym", "yoga", "wellness", "grooming", "beauty", "pilates")):
        terminology = {"lead": "Client Booking", "deal": "Session & Membership", "account": "Member Profile", "leakage": "No-Show Appointments & Lapsed Renewals"}
        fields = ["Service / Membership Plan", "Preferred Specialist", "Appointment Date & Time", "First-Time vs Member", "City / Branch"]
        stages = ["Inquiry Received", "Slot Selected", "Appointment Confirmed", "Session Completed", "Membership Renewed"]
        deal_value_inr, deal_value_usd = 24000, 450
        verified_tag = "Membership & Slot Receipt • 97% conf"
        sample_buyer_msg = f"Looking to book an executive wellness session & annual plan at {title_label}."
        sample_reply_inr = "Confirmed tomorrow at 11:00 AM with your specialist. Verified annual membership: ₹24,000."
        sample_reply_usd = "Confirmed tomorrow at 11:00 AM with your specialist. Verified annual membership: $450."
    elif any(k in lower for k in ("logistics", "transport", "fleet", "courier", "shipping", "cargo", "warehouse", "freight")):
        terminology = {"lead": "Shipment RFQ", "deal": "Dedicated Lane Contract", "account": "Shipper Account", "leakage": "Unquoted Backhaul Capacity"}
        fields = ["Origin -> Destination", "Load Weight / Volume", "Dispatch Date", "Vehicle Type", "Contract Frequency"]
        stages = ["RFQ Received", "Lane Costed", "Quote Sent", "Dispatch Booked", "Invoiced & Settled"]
        deal_value_inr, deal_value_usd = 640000, 11000
        verified_tag = "Rate Card Receipt • 96% conf"
        sample_buyer_msg = f"Need weekly 20ft container dispatch rates from Chennai to Bengaluru via {title_label}."
        sample_reply_inr = "Confirmed weekly lane availability. Verified contract rate: ₹6,40,000/quarter with live POD."
        sample_reply_usd = "Confirmed weekly lane availability. Verified contract rate: $11,000/quarter with live POD."
    elif any(k in lower for k in ("saas", "software", "agency", "marketing", "it ", "consult", "legal", "ca ", "tax", "finance")):
        terminology = {"lead": "Discovery Lead", "deal": "Proposal & Retainer", "account": "Client Organization", "leakage": "Stalled Proposals & Slow Scoping"}
        fields = ["Service / Plan Scope", "Monthly / Project Budget", "Discovery Call Slot", "Decision Maker Role", "Go-Live Target"]
        stages = ["Inbound Lead", "Discovery Qualified", "Discovery Call Booked", "Proposal Sent", "Retainer Signed"]
        deal_value_inr, deal_value_usd = 240000, 4500
        verified_tag = "SOW & Retainer Receipt • 97% conf"
        sample_buyer_msg = f"Can we schedule a scoping call for a Q1 retainer with {title_label}?"
        sample_reply_inr = "Discovery call confirmed Thursday 3:00 PM. Verified retainer scope: ₹2,40,000."
        sample_reply_usd = "Discovery call confirmed Thursday 3:00 PM. Verified retainer scope: $4,500."
    elif any(k in lower for k in ("hotel", "resort", "hospitality", "homestay", "travel", "tour")):
        terminology = {"lead": "Guest Inquiry", "deal": "Stay & Package Reservation", "account": "Traveler / Corporate Group", "leakage": "Unconfirmed Room & Group Quotes"}
        fields = ["Check-In & Check-Out", "Room Category & Guests", "Airport Pickup / Meals", "Corporate vs Leisure", "Special Requests"]
        stages = ["Inquiry Received", "Availability Checked", "Itinerary & Quote Sent", "Advance Confirmed", "Checked In"]
        deal_value_inr, deal_value_usd = 42000, 750
        verified_tag = "Tariff & Inventory Receipt • 98% conf"
        sample_buyer_msg = f"Hi, looking for 3 deluxe suites for a corporate weekend retreat at {title_label}."
        sample_reply_inr = "3 deluxe suites reserved for Friday–Sunday. Verified package tariff: ₹42,000 incl. breakfast & transfers."
        sample_reply_usd = "3 deluxe suites reserved for Friday–Sunday. Verified package tariff: $750 incl. breakfast & transfers."
    elif any(k in lower for k in ("furniture", "interior", "decor", "home", "modular", "kitchen")):
        terminology = {"lead": "Design Inquiry", "deal": "Custom Furniture & Interior Order", "account": "Homeowner / Studio Client", "leakage": "Unfollowed Showroom Estimates"}
        fields = ["Room / Furniture Scope", "Wood & Finish Selection", "Measurement Slot", "Estimated Budget Band", "Delivery Target"]
        stages = ["Showroom Inquiry", "Design Consult Booked", "3D Layout & Quote Sent", "Production Started", "Installed"]
        deal_value_inr, deal_value_usd = 215000, 3800
        verified_tag = "Material & BOQ Receipt • 97% conf"
        sample_buyer_msg = f"Can we book a showroom consult for custom oak dining & wardrobe units at {title_label}?"
        sample_reply_inr = "Consult booked for Saturday 12:00 PM. Verified custom modular estimate: ₹2,15,000 with 5-year warranty."
        sample_reply_usd = "Consult booked for Saturday 12:00 PM. Verified custom modular estimate: $3,800 with 5-year warranty."
    elif any(k in lower for k in ("solar", "energy", "rooftop", "epc")):
        terminology = {"lead": "Project Inquiry", "deal": "Site Survey & BOQ Proposal", "account": "Commercial / Homeowner Client", "leakage": "Unfollowed Site Surveys"}
        fields = ["Project Capacity / Scope", "Estimated Budget Band", "Site Survey Slot", "Property Location", "Target Completion Date"]
        stages = ["Project Inquiry", "Requirement Qualified", "Site Survey Booked", "BOQ & Quote Sent", "Project Won"]
        deal_value_inr, deal_value_usd = 850000, 14500
        verified_tag = "BOQ & Subsidy Receipt • 97% conf"
        sample_buyer_msg = f"We need a 25kW commercial rooftop installation & subsidy quote from {title_label}."
        sample_reply_inr = "Site survey booked for Wednesday 10:30 AM. Verified 25kW turnkey BOQ: ₹8,50,000."
        sample_reply_usd = "Site survey booked for Wednesday 10:30 AM. Verified 25kW turnkey BOQ: $14,500."
    elif any(k in lower for k in ("architect", "construct", "renovation", "civil", "remodel", "contractor")):
        terminology = {"lead": "Project Brief", "deal": "Design & Turnkey Build Contract", "account": "Property Owner / Developer", "leakage": "Unfollowed Site Visits & BOQ Drafts"}
        fields = ["Built-Up Area (Sq Ft)", "Structural vs Interior Scope", "Site Visit Slot", "Estimated Project Budget", "Completion Target"]
        stages = ["Brief Received", "Site Inspection", "Concept & BOQ Sent", "Agreement Signed", "Handover Completed"]
        deal_value_inr, deal_value_usd = 1250000, 22000
        verified_tag = "Structural BOQ Receipt • 97% conf"
        sample_buyer_msg = f"Looking for architectural design & turnkey renovation for a 3,200 sq ft commercial property with {title_label}."
        sample_reply_inr = "Principal architect site inspection confirmed Thursday 11:00 AM. Verified Phase-1 concept & BOQ fee: ₹12,50,000."
        sample_reply_usd = "Principal architect site inspection confirmed Thursday 11:00 AM. Verified Phase-1 concept & BOQ fee: $22,000."
    elif any(k in lower for k in ("legal", "lawyer", "advocate", "chartered", "audit", "compliance")):
        terminology = {"lead": "Matter Inquiry", "deal": "Advisory & Compliance Retainer", "account": "Corporate / Individual Client", "leakage": "Missed Consultations & Filing Deadlines"}
        fields = ["Matter / Filing Category", "Jurisdiction / Entity Type", "Partner Consult Slot", "Urgency / Due Date", "Retainer Band"]
        stages = ["Matter Intake", "Conflict Check", "Partner Consult Booked", "Engagement Letter Sent", "Retainer Active"]
        deal_value_inr, deal_value_usd = 75000, 1400
        verified_tag = "Engagement Fee Receipt • 98% conf"
        sample_buyer_msg = f"Need annual corporate compliance, GST/tax filing & contract review with {title_label}."
        sample_reply_inr = "Partner consultation confirmed tomorrow 4:00 PM. Verified annual compliance retainer: ₹75,000."
        sample_reply_usd = "Partner consultation confirmed tomorrow 4:00 PM. Verified annual compliance retainer: $1,400."
    elif any(k in lower for k in ("electronics", "mobile", "laptop", "appliance", "repair", "cctv", "computer")):
        terminology = {"lead": "Service Ticket", "deal": "Diagnostic & Repair Order", "account": "Device Owner / Office Account", "leakage": "Unconfirmed Pickups & Spare Approvals"}
        fields = ["Device Model & Issue", "Pickup vs Walk-In", "Warranty / Serial Status", "Diagnostic Slot", "Part Approval Budget"]
        stages = ["Ticket Logged", "Technician Assigned", "Diagnostic Quote Sent", "Repaired & QA Tested", "Delivered"]
        deal_value_inr, deal_value_usd = 8500, 160
        verified_tag = "Spare Part Rate Receipt • 98% conf"
        sample_buyer_msg = f"Need doorstep pickup & screen/board replacement quote for a workstation from {title_label}."
        sample_reply_inr = "Doorstep pickup scheduled today 3:30 PM. Verified OEM replacement & labor quote: ₹8,500."
        sample_reply_usd = "Doorstep pickup scheduled today 3:30 PM. Verified OEM replacement & labor quote: $160."
    elif any(k in lower for k in ("insurance", "loan", "mortgage", "wealth", "mutual", "finserv")):
        terminology = {"lead": "Coverage / Loan Lead", "deal": "Policy & Underwriting File", "account": "Policyholder / Borrower", "leakage": "Stalled KYC & Unclosed Proposals"}
        fields = ["Policy / Loan Amount", "Tenure & Risk Profile", "KYC Documents Status", "Advisor Call Slot", "Existing Portfolio"]
        stages = ["Quote Requested", "Eligibility Checked", "Illustration Shared", "KYC & Underwriting", "Issued & Active"]
        deal_value_inr, deal_value_usd = 45000, 850
        verified_tag = "Policy Illustration Receipt • 98% conf"
        sample_buyer_msg = f"Can you share family health + term protection illustrations and annual premium from {title_label}?"
        sample_reply_inr = "Verified tax-saving family protection comparison ready. Annual premium quote: ₹45,000 + advisor call today 5:00 PM."
        sample_reply_usd = "Verified protection comparison ready. Annual premium quote: $850 + advisor call today 5:00 PM."
    elif any(k in lower for k in ("veterinary", "vet", "pet", "dog", "cat", "groom")):
        terminology = {"lead": "Pet Care Inquiry", "deal": "Vet & Grooming Package", "account": "Pet Parent Profile", "leakage": "Missed Vaccination & Spa Reminders"}
        fields = ["Pet Species & Breed", "Service (Checkup / Grooming / Boarding)", "Appointment Slot", "Vaccination History", "Dietary Needs"]
        stages = ["Care Inquiry", "Slot Reserved", "Check-In Completed", "Treatment / Grooming Done", "Next Booster Scheduled"]
        deal_value_inr, deal_value_usd = 6500, 120
        verified_tag = "Care Tariff Receipt • 98% conf"
        sample_buyer_msg = f"Hi, looking to book full spa grooming + annual vaccination checkup at {title_label}."
        sample_reply_inr = "Appointment confirmed with Dr. Priya Saturday 10:30 AM. Verified wellness & spa package: ₹6,500."
        sample_reply_usd = "Appointment confirmed Saturday 10:30 AM. Verified wellness & spa package: $120."
    elif any(k in lower for k in ("grocery", "supermarket", "mart", "kirana", "fmcg", "dairy")):
        terminology = {"lead": "Order / B2B Stock Lead", "deal": "Bulk & Subscription Dispatch", "account": "Household / Trade Buyer", "leakage": "Missed Morning Slots & Repeat Restocks"}
        fields = ["SKU / Basket List", "Delivery Frequency", "Morning / Evening Slot", "Delivery Pin Code", "Payment Mode"]
        stages = ["Basket Received", "Stock Verified", "Dispatch Slot Locked", "Out for Delivery", "Auto-Reorder Active"]
        deal_value_inr, deal_value_usd = 55000, 980
        verified_tag = "Wholesale Catalog Receipt • 97% conf"
        sample_buyer_msg = f"Need weekly pantry & fresh dairy bulk restock quotation for 40 office staff from {title_label}."
        sample_reply_inr = "Verified weekly office restock catalog attached: ₹55,000/month with 7:00 AM priority dispatch."
        sample_reply_usd = "Verified weekly office restock catalog attached: $980/month with 7:00 AM priority dispatch."
    elif any(k in lower for k in ("printing", "packaging", "corrugated", "label", "signage", "merch")):
        terminology = {"lead": "Print RFQ", "deal": "Custom Print & Packaging Run", "account": "Brand / Retail Client", "leakage": "Unfollowed Artwork Proofs & MOQ Quotes"}
        fields = ["Print Spec & GSM / Material", "Batch Quantity (MOQ)", "Artwork Proof Status", "Finish (Foil / UV / Matte)", "Dispatch Deadline"]
        stages = ["RFQ & Specs", "Artwork Proofed", "Sample Approved", "Production Print", "Dispatched"]
        deal_value_inr, deal_value_usd = 95000, 1750
        verified_tag = "MOQ Costing Receipt • 97% conf"
        sample_buyer_msg = f"Need 5,000 matte-laminated custom rigid product boxes quoted from {title_label}."
        sample_reply_inr = "Artwork check complimentary! Verified 5,000-unit 350GSM box quote: ₹95,000 with 6-day dispatch."
        sample_reply_usd = "Artwork check complimentary! Verified 5,000-unit quote: $1,750 with 6-day dispatch."
    else:
        terminology = {
            "lead": f"{title_label} Inquiry",
            "deal": f"{title_label} Priority Order",
            "account": f"{title_label} Client",
            "leakage": "Slow Lead Replies & Unfollowed Quotes",
        }
        fields = [
            f"{title_label} Requirement",
            "Budget / Order Value",
            "Preferred Date & Time Slot",
            "Location / Delivery City",
            "Priority & Notes",
        ]
        stages = [
            "New Inquiry",
            "AI Qualified (BANT)",
            "Slot / Demo Booked",
            "Verified Quote Sent",
            "Closed Won",
        ]

    from backend.core.brand import get_brand_config
    brand_name = get_brand_config().name
    return {
        "sector_key": slug,
        "sector_label": title_label,
        "summary": f"Custom-morphed {brand_name} operating blueprint for {title_label}: customizable stages, fields, BANT rules, and automated fulfillment.",
        "terminology": terminology,
        "fields": fields,
        "stages": stages,
        "deal_value_inr": deal_value_inr,
        "deal_value_usd": deal_value_usd,
        "verified_tag": verified_tag,
        "sample_buyer_message": sample_buyer_msg,
        "sample_concierge_reply_inr": sample_reply_inr,
        "sample_concierge_reply_usd": sample_reply_usd,
        "bant_rules": {
            "budget": f"Verified budget range for {title_label}",
            "authority": "Decision maker / buyer confirmed",
            "need": f"Exact {title_label} requirements captured",
            "timeline": "Preferred slot or delivery date locked",
        },
        "automations": [
            f"Custom {title_label} Client Bot replacing generic replies in <2s",
            "Dotted-underline evidence receipts preventing quote & pricing hallucinations",
            "48-hour rotting-deal alerts with 2-hour Human Takeover safety gate",
        ],
        "qr_headline": f"Scan to Connect With {title_label} & Book Instantly",
        "sample_context": f"{title_label} managing custom inquiries, automated bot fulfillment, and GST/VAT invoicing.",
        "scripts_10_languages": _build_10_language_scripts(
            title_label, terminology["deal"], terminology["lead"]
        ),
        "client_bot": _build_client_bot_profile(
            slug, title_label, terminology, fields, stages, user_need_hint=raw
        ),
        "visual_image": _select_niche_visual(raw),
        "morph_seconds": 1.3,
    }
