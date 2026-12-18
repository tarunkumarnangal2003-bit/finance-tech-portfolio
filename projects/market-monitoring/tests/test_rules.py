"""Each rule on a tiny hand-built feed, so the expected answer is obvious."""

from mktmon.feed import Bar
from mktmon.rules import check

S = ["SIM.X"]


def feed(prices, received=None, drop=(), dup=()):
    bars = []
    for m, p in enumerate(prices):
        if m in drop:
            continue
        bars.append(Bar("SIM.X", m, p, (received or {}).get(m, m)))
        if m in dup:
            bars.append(Bar("SIM.X", m, p, m))
    return bars


def walk(n):
    return [100 + 0.01 * i for i in range(n)]       # always changing, no big moves


def rules(alerts):
    return sorted((a.rule, a.start, a.end, a.detected_at) for a in alerts)


def test_clean_feed_raises_nothing():
    assert check(feed(walk(60)), [], S, 60) == []


def test_single_missing_bar_is_tolerated_but_two_are_a_gap():
    assert check(feed(walk(60), drop={10}), [], S, 60) == []
    assert rules(check(feed(walk(60), drop={10, 11, 12}), [], S, 60)) == [("GAP", 10, 12, 11)]


def test_stale_detected_on_tenth_identical_price():
    p = walk(60)
    for m in range(20, 32):
        p[m] = p[20]
    assert rules(check(feed(p), [], S, 60)) == [("STALE", 20, 31, 29)]


def test_bad_tick_out_and_back_is_a_spike():
    p = walk(60)
    p[30] = p[30] * 1.08
    assert rules(check(feed(p), [], S, 60)) == [("SPIKE", 30, 30, 31)]


def test_genuine_jump_that_stays_is_not_a_spike():
    p = walk(60)
    p[30:] = [x * 1.08 for x in p[30:]]                 # real repricing: no reversal
    assert check(feed(p), [], S, 60) == []


def test_duplicate_and_late():
    al = check(feed(walk(60), received={40: 45, 41: 46}, dup={5}), [], S, 60)
    assert rules(al) == [("DUPLICATE", 5, 5, 5), ("LATE", 40, 41, 45)]


def test_api_errors_grouped_into_one_alert():
    al = check(feed(walk(60)), [7, 8, 9], S, 60)
    assert rules(al) == [("API_ERROR", 7, 9, 7)]
