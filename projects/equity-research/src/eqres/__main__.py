"""CLI: python -m eqres run --cik 1594805 --export out.json [--facts saved.json]"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from .export import build
from .source import fetch


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="eqres")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="fetch filings, analyse, export JSON")
    r.add_argument("--cik", type=int, default=1594805, help="SEC CIK (default: Shopify Inc.)")
    r.add_argument("--years", type=int, default=6)
    r.add_argument("--export", required=True)
    r.add_argument("--facts", help="use a saved company-facts JSON instead of downloading")
    a = p.parse_args(argv)
    facts = json.load(open(a.facts)) if a.facts else fetch(a.cik)
    out = build(facts, a.cik, date.today().isoformat(), a.years)
    for c in out["checks"]:
        print(f"[{c['status']}] {c['check']}: {c['detail']}")
    if any(c["status"] == "FAIL" for c in out["checks"]):
        print("Not exported: a check failed.", file=sys.stderr)
        return 1
    with open(a.export, "w") as f:
        json.dump(out, f, indent=1)
    base = out["scenarios"][1]
    print(f"{out['meta']['company']}: {len(out['years'])} years; base-case value/share {base['per_share']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
