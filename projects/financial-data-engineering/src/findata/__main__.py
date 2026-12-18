"""python -m findata run [--db data.db] [--years 2] [--export site.json] [--payload saved.json]"""

import argparse
import json
import logging
from datetime import date, timedelta
from pathlib import Path

from . import export
from .pipeline import connect, run


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="findata")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="extract, load and check Bank of Canada series")
    r.add_argument("--db", default=":memory:")
    r.add_argument("--years", type=int, default=2)
    r.add_argument("--export", type=Path, help="write website JSON here")
    r.add_argument("--payload", type=Path, help="load a saved API response instead of calling the API")
    a = p.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    as_of = date.today()
    start = (as_of - timedelta(days=365 * a.years)).isoformat()
    payload = json.loads(a.payload.read_text()) if a.payload else None
    conn = connect(a.db)
    result = run(conn, start, as_of, payload)
    fails = [c for c in result["checks"] if c.status == "FAIL"]
    if a.export:
        a.export.parent.mkdir(parents=True, exist_ok=True)
        a.export.write_text(json.dumps(export.build(conn, result, as_of), indent=2))
    print(f"{result['rows']} rows, {result['inserted']} new, {result['updated']} updated, "
          f"{result['rejected']} rejected, {len(fails)} failed checks")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
