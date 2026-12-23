"""Safe semantic diagnostics: no source values, dates, raw labels or unknown text."""
from funds.kabulab import STAGES

SAFE_REASONS = frozenset({
    "unexpected_status", "empty_body", "size_limit_exceeded",
    "unexpected_content_type", "ambiguous candidate count", "ambiguous NAV header",
    "ambiguous header layout", "missing or duplicate fund row", "invalid NAV",
    "nested table", "incomplete table", "unclosed cell", "unclosed row",
    "no unique dated fund card", "index card and row disagree",
    "index card and row disagree (NAV)", "index card and row disagree (previous NAV)",
    "index card and row disagree (stage)",
    "duplicate nested forecast card", "duplicate nested final card",
    "duplicate explicit card", "missing explicit card", "missing required card fields",
    "duplicate card field", "invalid basis date", "unknown stage", "missing or invalid NAV",
    "unsupported final NAV label", "invalid card month/day", "invalid yen",
    "invalid forecast range", "invalid forecast fields", "invalid previous NAV",
    "nonpositive NAV", "nonpositive NAV or inverted range", "forecast NAV outside range",
    "missing nested final card", "missing nested forecast card",
    "innovation card structure missing", "fund not found in visible DOM",
    "fund card label context not found", "invalid HTML size", "invalid fixture input",
    "unclosed hidden element", "invalid trial context", "outside reviewed trial calendar",
    "different slot and fetch dates", "no same-day trial basis",
    "invalid source date", "unresolved source year", "unexpected business date",
    "JST timestamp required", "blocked by robots",
})

def safe_reason(exc):
    if isinstance(exc, ValueError) and str(exc) in SAFE_REASONS:
        return str(exc)
    # Do not emit arbitrary exception messages or dynamic class names.
    return "unclassified value error" if isinstance(exc, ValueError) else "unexpected error"

def new_diagnostic(fund):
    if fund not in {"all_country", "innovation"}:
        raise ValueError("unknown diagnostic fund")
    return {"schema": 1, "fund": fund, "phase": "fetch",
            "row_extracted": None, "card_extracted": False,
            "row_card_agreement": None, "forecast_range_valid": None,
            "basis_verified": False, "stage": None, "error": None}

def note_card(record, card):
    stage = card.get("stage")
    if stage not in STAGES:
        raise ValueError("unknown stage")
    record["card_extracted"] = True
    record["stage"] = stage
    if record["fund"] == "all_country":
        record["row_card_agreement"] = True
    if STAGES[stage] == "forecast":
        # The successful parser already validated bounds and positivity.
        record["forecast_range_valid"] = True

def note_failure(record, exc):
    reason = safe_reason(exc)
    record["error"] = reason
    if reason.startswith("index card and row disagree"):
        record["row_card_agreement"] = False
    if reason in {"invalid forecast range", "nonpositive NAV or inverted range",
                  "forecast NAV outside range"}:
        record["forecast_range_valid"] = False
    return reason
