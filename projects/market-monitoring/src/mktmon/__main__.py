"""python -m mktmon report [--seed N] | python -m mktmon export PATH"""

import argparse
import json
from pathlib import Path

from . import __version__
from .engine import connect, load_queries, run_monitoring, run_report
from .incidents import sla_summary
from .validate import grade


def build_export(seed: int = 42) -> dict:
    conn = connect()
    run_id, session, alerts, incidents = run_monitoring(conn, seed)
    return {
        "meta": {"data_source": "SIMULATED", "engine_version": __version__, "seed": seed,
                 "disclaimer": "All prices, symbols, faults and resolution times are simulated. "
                               "This is a portfolio project, not a production monitoring system.",
                 "session_minutes": 390, "symbols": 8},
        "headline": {"bars_received": len(session.bars), "alerts": len(alerts), "incidents": len(incidents),
                     "high_severity": sum(1 for i in incidents if i.severity == "HIGH")},
        "validation": grade(session.faults, incidents),
        "sla": sla_summary(incidents),
        "reports": {n: run_report(conn, n, run_id) for n in load_queries()},
    }


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="mktmon")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report"); r.add_argument("--seed", type=int, default=42)
    e = sub.add_parser("export"); e.add_argument("path", type=Path); e.add_argument("--seed", type=int, default=42)
    a = p.parse_args(argv)
    data = build_export(a.seed)
    if a.cmd == "export":
        a.path.parent.mkdir(parents=True, exist_ok=True)
        a.path.write_text(json.dumps(data, indent=2))
        v = data["validation"]
        print(f"Wrote {a.path}: {v['correctly_detected']}/{v['injected_faults']} faults detected, "
              f"{v['false_incidents']} false incidents")
    else:
        print("SIMULATED DATA", json.dumps({k: data[k] for k in ("headline", "validation")}, indent=2))
        for name, rows in data["reports"].items():
            print(f"\n{name}")
            for row in rows:
                print("  ", row)


if __name__ == "__main__":
    main()
