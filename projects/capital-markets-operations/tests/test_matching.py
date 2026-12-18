"""Matching rules tested on tiny, hand-built examples so each rule is easy to see."""

from dataclasses import replace
from datetime import date

from tradeops.matching import amounts_agree, match, severity, within_bps
from tradeops.models import Confirmation, Trade

TD, SD = date(2026, 12, 14), date(2026, 12, 15)


def make_trade(trade_id="T1", **kw):
    base = dict(trade_id=trade_id, trade_date=TD, settle_date=SD, isin="CASIMEQ00010",
                asset_class="EQUITY", side="BUY", quantity=1000, price=50.0, currency="CAD",
                counterparty="BROKER-A", account="CUST-ACCT-001", net_amount=50_000.0)
    base.update(kw)
    return Trade(**base)


def confirm_for(trade, confirm_id="C1", **kw):
    c = Confirmation(confirm_id=confirm_id, our_ref=trade.trade_id, trade_date=trade.trade_date,
                     settle_date=trade.settle_date, isin=trade.isin, side=trade.side,
                     quantity=trade.quantity, price=trade.price, currency=trade.currency,
                     counterparty=trade.counterparty, account=trade.account,
                     net_amount=trade.net_amount)
    return replace(c, **kw)


def only(results):
    assert len(results) == 1, results
    return results[0]


# --- tolerance helpers -------------------------------------------------------

def test_within_bps():
    assert within_bps(100.009, 100.0, 1.0)        # 0.9 bp
    assert not within_bps(100.011, 100.0, 1.0)   # 1.1 bp
    assert within_bps(0, 0, 1.0)


def test_amounts_agree_has_a_minimum_tolerance():
    assert amounts_agree(100.99, 100.00)          # under $1 is ignored
    assert not amounts_agree(102.00, 100.00)


# --- outcomes ---------------------------------------------------------------

def test_identical_records_match_on_reference():
    t = make_trade()
    r = only(match([t], [confirm_for(t)], set()))
    assert (r.status, r.category, r.method) == ("MATCHED", "MATCHED", "PRIMARY")


def test_quantity_break_is_reported_as_root_cause_not_amount():
    t = make_trade()
    c = confirm_for(t, quantity=2000, net_amount=100_000.0)
    r = only(match([t], [c], set()))
    assert r.category == "QUANTITY_MISMATCH"
    assert r.mismatched_fields == ["quantity", "net_amount"]
    assert r.amount_difference == 50_000.0


def test_side_mismatch_is_always_high_severity():
    t = make_trade(net_amount=10.0)
    r = only(match([t], [confirm_for(t, side="SELL")], set()))
    assert r.category == "SIDE_MISMATCH" and r.severity == "HIGH"


def test_missing_reference_falls_back_to_economic_match():
    t = make_trade()
    r = only(match([t], [confirm_for(t, our_ref=None)], set()))
    assert (r.status, r.method) == ("MATCHED", "SECONDARY")


def test_secondary_match_refuses_to_guess_between_two_candidates():
    t1, t2 = make_trade("T1"), make_trade("T2")
    results = match([t1, t2], [confirm_for(t1, our_ref=None)], set())
    cats = sorted(r.category for r in results)
    assert cats == ["MISSING_AT_COUNTERPARTY", "MISSING_AT_COUNTERPARTY", "MISSING_INTERNAL"]


def test_unconfirmed_trade_and_unknown_confirmation():
    t = make_trade()
    stray = confirm_for(make_trade("T999", quantity=700, net_amount=35_000.0), confirm_id="C9")
    cats = sorted(r.category for r in match([t], [stray], set()))
    assert cats == ["MISSING_AT_COUNTERPARTY", "MISSING_INTERNAL"]


def test_wrong_reference_with_identical_economics_matches_but_is_noted():
    t = make_trade()
    r = only(match([t], [confirm_for(t, our_ref="T999")], set()))
    assert (r.status, r.method) == ("MATCHED", "SECONDARY")
    assert r.mismatched_fields == ["reference"]


def test_duplicate_confirmation_is_flagged_once():
    t = make_trade()
    c = confirm_for(t)
    results = match([t], [c, replace(c, confirm_id="C1D")], set())
    cats = sorted(r.category for r in results)
    assert cats == ["DUPLICATE_CONFIRMATION", "MATCHED"]


def test_quarantined_trade_blocks_its_confirmation():
    t = make_trade()
    r = only(match([t], [confirm_for(t)], {"T1"}))
    assert r.category == "BLOCKED_BY_DATA_QUALITY"


def test_severity_bands_use_cad_equivalent():
    assert severity("PRICE_MISMATCH", 50_000, "CAD") == "LOW"
    assert severity("PRICE_MISMATCH", 80_000, "USD") == "MEDIUM"     # 80k * 1.37 = 109.6k CAD
    assert severity("PRICE_MISMATCH", 1_000_000, "CAD") == "HIGH"
