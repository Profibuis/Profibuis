"""Fuzzy Typo Correction & Sector/Intent Normalizer for Profibuis Teri™ & Morph™.

Handles real-world user typos (e.g. 'restaurent' -> 'restaurant', 'hotle' -> 'hotel',
'clnic' -> 'clinic', 'jwellery' -> 'jewelry', 'pharamcy' -> 'pharmacy') in <1ms.
"""

from __future__ import annotations

import difflib
import re
from typing import Dict, List, Tuple


EXACT_TYPO_MAP: Dict[str, str] = {
    "restaurent": "restaurant",
    "resturant": "restaurant",
    "restuarant": "restaurant",
    "restraunt": "restaurant",
    "hotle": "hotel",
    "hotal": "hotel",
    "clnic": "clinic",
    "clinc": "clinic",
    "hosptial": "hospital",
    "hospitl": "hospital",
    "pharamcy": "pharmacy",
    "pharmcy": "pharmacy",
    "jwellery": "jewelry",
    "jewelery": "jewelry",
    "jewelary": "jewelry",
    "saloon": "salon",
    "bussiness": "business",
    "buisness": "business",
    "logisitcs": "logistics",
    "logistcs": "logistics",
    "delearship": "dealership",
    "dealrship": "dealership",
    "automoble": "automobile",
    "nursary": "nursery",
    "nurserry": "nursery",
    "botnical": "botanical",
    "bakry": "bakery",
    "bakeery": "bakery",
    "coching": "coaching",
    "tution": "tuition",
    "fittness": "fitness",
    "jewllery": "jewelry",
    "photgraphy": "photography",
    "weding": "wedding",
    "furnitre": "furniture",
    "interier": "interior",
    "constuction": "construction",
    "architecure": "architecture",
    "usrs": "users",
    "pricng": "pricing",
    "prise": "price",
    "secrity": "security",
    "privcy": "privacy",
    "whatsap": "whatsapp",
    "watsapp": "whatsapp",
    "whatapp": "whatsapp",
    "invoce": "invoice",
    "quikbooks": "quickbooks",
    "migrat": "migrate",
    "excell": "excel",
    "dashbord": "dashboard",
    "analytcs": "analytics",
    "electonics": "electronics",
    "electroncs": "electronics",
    "applince": "appliance",
    "insurence": "insurance",
    "insuranc": "insurance",
    "veternary": "veterinary",
    "veterinry": "veterinary",
    "printng": "printing",
    "packging": "packaging",
    "supermrket": "supermarket",
    "grocry": "grocery",
    "archtect": "architecture",
    "constrction": "construction",
    "accouting": "accounting",
    "consultng": "consulting",
    "softwre": "software",
    "travl": "travel",
    "caterng": "catering",
    "opticls": "optical",
    "diagnostc": "diagnostic",
}

CANONICAL_LEXICON: Tuple[str, ...] = (
    "restaurant", "hotel", "resort", "hospitality", "nursery", "botanical", "plant", "garden",
    "florist", "greenhouse", "bakery", "cafe", "coffee", "catering", "kitchen", "bistro",
    "chocolate", "confectionery", "patisserie", "pastry", "dessert", "gelato", "cake", "tea",
    "clinic", "hospital", "dental", "dentist", "pharmacy", "medical", "healthcare", "doctor",
    "optical", "physiotherapy", "diagnostic", "veterinary", "salon", "spa", "fitness", "gym",
    "yoga", "pilates", "wellness", "beauty", "jewelry", "jewellery", "boutique", "fashion",
    "apparel", "clothing", "retail", "store", "shop", "furniture", "interior", "architecture",
    "construction", "renovation", "dealership", "automobile", "showroom", "vehicle", "garage",
    "logistics", "transport", "fleet", "courier", "shipping", "cargo", "warehouse",
    "manufacturing", "factory", "solar", "energy", "rooftop", "engineering", "realestate",
    "property", "builder", "broker", "coaching", "academy", "school", "institute", "edtech",
    "software", "agency", "marketing", "consulting", "legal", "finance", "accounting",
    "insurance", "photography", "wedding", "event", "travel", "tourism", "grocery",
    "supermarket", "electronics", "repair", "appliance", "printing", "packaging", "textile", "agriculture",
    "veterinary", "grooming", "insurance", "wealth", "loan", "lawyer", "advocate", "audit", "dairy",
    "pricing", "price", "pilot", "trial", "discount", "plan", "tier", "users", "seats",
    "privacy", "security", "dpdp", "gdpr", "trai", "whatsapp", "invoice", "tally",
    "quickbooks", "xero", "gst", "vat", "pipeline", "revenue", "stalled", "revive",
    "takeover", "flyer", "migrate", "excel", "spreadsheet", "onboarding", "sandbox",
    "dashboard", "analytics", "olap", "digest", "csat", "founder", "founders",
)

STOP_NON_SECTOR_WORDS = {
    "hi", "hello", "hey", "hii", "helo", "namaste", "hola", "thanks", "thank", "ok", "okay",
    "cool", "great", "awesome", "yes", "no", "maybe", "please", "help", "what", "who",
    "why", "how", "when", "where", "which", "can", "you", "your", "good", "morning",
    "evening", "afternoon", "nice", "meet", "doing", "fine", "bye", "test", "testing",
    "have", "with", "this", "that", "there", "their", "about", "from", "into", "make",
    "need", "want", "looking", "could", "would", "should", "does", "many", "much",
    "voice", "microphone", "recording", "speech", "audio", "phone", "call",
    "refund", "cancel", "cancellation", "credit", "money", "guarantee", "policy",
    "branch", "location", "mobile", "tablet", "desktop", "role", "roles", "permission",
    "bant", "score", "lead", "leads", "deal", "deals", "sale", "sales", "quote", "quotes",
}


def autocorrect_query(text: str) -> Tuple[str, List[str]]:
    """Corrects common typos and close misspellings across industry & Profibuis domain terms."""
    raw = (text or "").strip()
    if not raw:
        return "", []

    tokens = re.findall(r"[A-Za-z0-9]+|[^A-Za-z0-9\s]+|\s+", raw)
    out: List[str] = []
    corrections: List[str] = []

    for tok in tokens:
        if not tok.isalpha() or len(tok) < 5:
            out.append(tok)
            continue
        low = tok.lower()
        if low in CANONICAL_LEXICON or low in STOP_NON_SECTOR_WORDS:
            out.append(tok)
            continue
        if low in EXACT_TYPO_MAP:
            rep = EXACT_TYPO_MAP[low]
            corrections.append(f"{tok} -> {rep}")
            out.append(rep)
            continue
        matches = difflib.get_close_matches(low, CANONICAL_LEXICON, n=1, cutoff=0.80)
        if matches and matches[0] != low:
            rep = matches[0]
            same_head = rep[0] == low[0] or (len(low) >= 2 and len(rep) >= 2 and rep[0] == low[1] and rep[1] == low[0])
            if same_head and abs(len(rep) - len(low)) <= 2:
                corrections.append(f"{tok} -> {rep}")
                out.append(rep)
                continue
        out.append(tok)

    corrected = "".join(out).strip()
    return corrected, corrections
