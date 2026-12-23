"""Date gate limited to the December 2026 diagnostic trial, not publication."""
from datetime import date, timedelta

from funds.basis_date import resolve_basis_date
from funds.kabulab import STAGES

TRIAL_START = date(2026, 12, 17)
TRIAL_END = date(2026, 12, 23)
# Independently reviewed trial dates (JPX and NYSE calendars). The 16th is
# included only as the previous-day reference for the first morning.
TRIAL_BUSINESS_DAYS = frozenset(date(2026, 12, d) for d in (16, 17, 18, 21, 22, 23))
SLOTS = {"morning", "evening", "manual"}


def expected_trial_basis(stage, fetched_jst, *, slot, slot_date):
    if (slot not in SLOTS or fetched_jst.utcoffset() != timedelta(hours=9)
            or stage not in STAGES):
        raise ValueError("invalid trial context")
    if not TRIAL_START <= slot_date <= TRIAL_END:
        raise ValueError("outside reviewed trial calendar")
    if fetched_jst.date() != slot_date:
        raise ValueError("different slot and fetch dates")
    status = STAGES[stage]
    if slot == "morning" and status == "final":
        prior_days = [d for d in TRIAL_BUSINESS_DAYS if d < slot_date]
        if prior_days:
            return max(prior_days)
    if slot_date not in TRIAL_BUSINESS_DAYS:
        raise ValueError("no same-day trial basis")
    return slot_date


def validate_trial_basis(card, fetched_jst, *, slot, slot_date):
    """Verify the source's own label against the independent trial target."""
    expected = expected_trial_basis(card["stage"], fetched_jst,
                                    slot=slot, slot_date=slot_date)
    if "basis_date" in card:
        if date.fromisoformat(card["basis_date"]) != expected:
            raise ValueError("unexpected business date")
        return expected
    return resolve_basis_date(card.get("basis_date_raw", ""), fetched_jst,
                              expected_date=expected, business_days=TRIAL_BUSINESS_DAYS)


def unique_nested_card(body, fund_id):
    """Do not choose between ambiguous matches or forecast and final cards."""
    from funds.innovation_card import extract_nested_final, extract_nested_forecast

    cards = []
    for extract in (extract_nested_forecast, extract_nested_final):
        try:
            cards.append(extract(body, fund_id))
        except ValueError as exc:
            # A different stage is expected not to match; invalid recognized
            # data should still fail rather than fall back to another layout.
            if str(exc) not in {"missing nested forecast card", "missing nested final card"}:
                raise
    if len(cards) != 1:
        raise ValueError("no unique dated fund card")
    return cards[0]


def matching_index_card(body, fund_id, listed):
    """Require one dated fund card whose values agree with the index row."""
    from funds.kabulab import yen
    card = unique_nested_card(body, fund_id)

    def value(key):
        v = card[key]
        return yen(v) if isinstance(v, str) else v

    if value("nav") != listed["nav"]:
        raise ValueError("index card and row disagree (NAV)")
    if value("previous_nav") != listed["previous_nav"]:
        raise ValueError("index card and row disagree (previous NAV)")
    if listed.get("stage") == "推定" and STAGES[card["stage"]] != "forecast":
        raise ValueError("index card and row disagree (stage)")
    return card
