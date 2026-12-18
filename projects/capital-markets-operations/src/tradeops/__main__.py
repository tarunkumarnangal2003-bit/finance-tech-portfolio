"""Command line entry point.

    python -m tradeops report                 # run a simulated day and print the reports
    python -m tradeops report --db ops.db     # keep the SQLite database to explore with SQL
    python -m tradeops export out.json        # write the JSON the website reads
"""

import argparse
from datetime import date
from pathlib import Path

from . import store
from .engine import run_simulated
from .export import export


def _print_table(title: str, rows: list) -> None:
    print(f"\n{title}")
    if not rows:
        print("  (none)")
        return
    cols = list(rows[0].keys())
    widths = [max(len(str(c)), *(len(str(r[c])) for r in rows)) for c in cols]
    print("  " + "  ".join(str(c).ljust(w) for c, w in zip(cols, widths)))
    for r in rows:
        print("  " + "  ".join(str(r[c]).ljust(w) for c, w in zip(cols, widths)))


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="tradeops", description="Simulated trade reconciliation")
    sub = parser.add_subparsers(dest="command", required=True)

    rep = sub.add_parser("report", help="run one simulated day and print operational reports")
    rep.add_argument("--db", default=":memory:", help="SQLite file to write (default: in memory)")
    rep.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 15))
    rep.add_argument("--trades", type=int, default=400)
    rep.add_argument("--seed", type=int, default=42)

    exp = sub.add_parser("export", help="write the website JSON")
    exp.add_argument("path", type=Path)
    exp.add_argument("--seed", type=int, default=42)

    args = parser.parse_args(argv)
    if args.command == "report":
        conn, outcome = run_simulated(args.db, args.as_of, args.trades, args.seed)
        print(f"Run {outcome.run_id}  (SIMULATED DATA)")
        for name in store.load_queries():
            _print_table(name, store.run_report(conn, name, outcome.run_id))
    else:
        summary = export(args.path, seed=args.seed)
        v = summary["validation"]
        print(f"Wrote {args.path}: {v['correctly_identified']}/{v['injected_breaks']} injected breaks "
              f"identified, {v['false_positives']} false positives")


if __name__ == "__main__":
    main()
