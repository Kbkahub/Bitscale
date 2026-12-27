"""Core logic for the guided first-run mock-up. No Streamlit here, so it can be tested on its own."""
import hashlib
import json
import random
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data"
CREDITS_PER_CELL = 1.2      # worked out from the challenge data: rows x columns x 1.2
TRIAL_CREDITS = 100         # brief: assume 100 trial credits
DEFAULT_ROWS = 10

RECIPES = json.loads((DATA / "recipes.json").read_text())

# Header words that tell us what a column holds (rules version; the AI version would read sample values too)
COLUMN_HINTS = {
    "business": ["business_name", "category", "place"],
    "name": ["first_name", "last_name", "full name", "name", "contact"],
    "company": ["company", "org", "organisation", "organization", "account"],
    "domain": ["domain", "web", "website", "url", "site"],
    "linkedin": ["linkedin"],
    "phone": ["phone", "mobile"],
}

# Default recipe per persona and need, plus two alternatives
PERSONA_RECIPES = {
    ("SDR / AE", "Emails"): ["work_email", "mobile", "linkedin"],
    ("SDR / AE", "Phones"): ["mobile", "work_email", "linkedin"],
    ("SDR / AE", "Company info"): ["firmographics", "linkedin", "work_email"],
    ("Outbound agency", "Emails"): ["decision_maker_email", "website", "business_phone"],
    ("Outbound agency", "Phones"): ["business_phone", "website", "decision_maker_email"],
    ("Outbound agency", "Company info"): ["website", "firmographics", "business_phone"],
    ("RevOps / GTM engineer", "Emails"): ["crm_fill", "work_email", "firmographics"],
    ("RevOps / GTM engineer", "Phones"): ["mobile", "crm_fill", "firmographics"],
    ("RevOps / GTM engineer", "Company info"): ["firmographics", "crm_fill", "linkedin"],
}

SOURCES = {
    "People / company search": "sample_people_search.csv",
    "Google Maps": "sample_google_maps.csv",
    "CSV upload (messy headers)": "sample_csv_upload.csv",
    "CRM import (HubSpot / Salesforce)": None,
}


def load_source(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / SOURCES[name]).fillna("")


def all_tools() -> list[str]:
    return pd.read_csv(DATA / "all_tools.csv")["tool"].tolist()


def detect_columns(df: pd.DataFrame) -> dict:
    """Map each known field type to the first column whose header matches."""
    found = {}
    for col in df.columns:
        low = col.lower()
        for kind, words in COLUMN_HINTS.items():
            if kind not in found and any(w in low for w in words):
                found[kind] = col
                break
    return found


def list_kind(cols: dict) -> str:
    if "business" in cols and "name" not in cols:
        return "local_business"
    return "people"


def _eligible(recipe_key: str, cols: dict) -> bool:
    """A recipe is only offered if the list has the inputs it needs."""
    for need in RECIPES[recipe_key]["needs"]:
        if need == "name" and "name" not in cols:
            return False
        if need == "company_or_domain" and not ({"company", "domain"} & cols.keys()):
            return False
        if need == "business" and "business" not in cols:
            return False
    return True


def recommend(persona: str, need: str, cols: dict) -> dict:
    """Return the pick, two alternatives, a reason and any warning."""
    kind = list_kind(cols)
    preferred = PERSONA_RECIPES.get((persona, need), PERSONA_RECIPES[("SDR / AE", need)])
    # Fallback ranking: recipes that fit the need first, then cheapest first
    rest = sorted(RECIPES, key=lambda k: (need not in RECIPES[k]["fits"], RECIPES[k]["columns"]))
    pool = [k for k in list(preferred) + rest if _eligible(k, cols)]
    fitting = [k for k in pool if need in RECIPES[k]["fits"]]
    order = list(dict.fromkeys(fitting + pool))  # fitting recipes first, keep order, drop repeats
    warning = None
    if kind == "local_business":
        if need == "Emails":
            warning = ("This looks like a Google Maps list of local businesses. Personal work emails are "
                       "rarely found for these. Business phone or website usually works better.")
        first = ["website", "business_phone"] if need == "Company info" else ["business_phone", "website"]
        order = first + [k for k in order if k not in first]
    pick, alts = order[0], order[1:3]
    have = ", ".join(f"{k} ({v})" for k, v in cols.items()) or "no recognisable columns"
    reason = f"Your list has: {have}. For “{need}”, this recipe usually works best."
    return {"pick": pick, "alternatives": alts, "reason": reason, "warning": warning, "kind": kind}


def credit_cost(rows: int, recipe_key: str) -> float:
    """Exact, deterministic cost: rows x columns x 1.2. Never estimated by AI."""
    return round(rows * RECIPES[recipe_key]["columns"] * CREDITS_PER_CELL, 1)


def expected_range(recipe_key: str, kind: str) -> tuple[int, int]:
    lo, hi = RECIPES[recipe_key]["found"]
    if kind == "local_business" and recipe_key in ("work_email", "decision_maker_email", "crm_fill"):
        return 5, 15
    return lo, hi


def _seeded(row_id: str, key: str) -> float:
    h = hashlib.md5(f"{row_id}|{key}".encode()).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


def simulate_run(df: pd.DataFrame, idx: list[int], recipe_key: str, cols: dict, kind: str) -> pd.DataFrame:
    """Demo enrichment. Values are fake (.example domains). Same row + recipe always gives the same result."""
    lo, hi = expected_range(recipe_key, kind)
    p_base = (lo + hi) / 200
    out = []
    for i in idx:
        row = df.loc[i]
        rid = "|".join(str(v) for v in row.values)
        domain = str(row.get(cols.get("domain", ""), "")) if "domain" in cols else ""
        reason = None
        p = p_base
        if kind == "people" and not domain:
            p *= 0.35
            reason = "No company domain in this row"
        if kind == "local_business" and recipe_key in ("work_email", "decision_maker_email", "crm_fill"):
            reason = "Local business: few public work emails"
        hit = _seeded(rid, recipe_key) < p
        if hit:
            value = _fake_value(row, recipe_key, cols, domain)
            out.append({"row": i + 1, "result": value, "status": "Found"})
        else:
            out.append({"row": i + 1, "result": "",
                        "status": "Not found: " + (reason or "No provider had a record")})
    return pd.DataFrame(out)


def _fake_value(row, recipe_key, cols, domain):
    dom = domain or "company.example"
    first = str(row.get(cols.get("name", ""), "x")).split()[0].lower() if "name" in cols else "contact"
    return {
        "work_email": f"{first}@{dom}",
        "decision_maker_email": f"owner@{dom}",
        "crm_fill": f"{first}@{dom} · title · 51-200",
        "mobile": "+91-000-111-2233",
        "business_phone": "+91-000-222-3344",
        "linkedin": f"linkedin.example/in/{first}",
        "website": dom,
        "firmographics": "51-200 · Software",
    }[recipe_key]
