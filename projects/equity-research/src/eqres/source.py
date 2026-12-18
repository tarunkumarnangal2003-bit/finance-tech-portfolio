"""Download a company's XBRL "company facts" from SEC EDGAR.

EDGAR's fair-access policy asks every automated client to send a descriptive
User-Agent with a contact address and to stay under 10 requests per second.
This project makes one request per run. The contact is a GitHub no-reply
address, so no personal email is published.
"""
from __future__ import annotations

import gzip
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
USER_AGENT = "TarunKumarPortfolio tarunkumarnangal2003-bit@users.noreply.github.com"


class SourceError(RuntimeError):
    """The filing data could not be fetched or is not in the expected shape."""


def fetch(cik: int, retries: int = 3, timeout: int = 30, opener=urlopen, sleep=time.sleep) -> dict:
    """Return the company-facts JSON for ``cik``, retrying transient failures with backoff."""
    req = Request(URL.format(cik=cik), headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate", "Host": "data.sec.gov"})
    last: Exception | None = None
    for attempt in range(retries):
        try:
            with opener(req, timeout=timeout) as resp:
                raw = resp.read()
                if raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                payload = json.loads(raw.decode("utf-8"))
            validate(payload)
            return payload
        except HTTPError as exc:
            if exc.code == 404:
                raise SourceError(f"No company facts for CIK {cik}") from exc
            if exc.code == 403:
                raise SourceError("EDGAR refused the request (403): check the User-Agent declaration") from exc
            last = exc
        except (URLError, TimeoutError, json.JSONDecodeError, SourceError) as exc:
            last = exc
        if attempt < retries - 1:
            sleep(2 ** (attempt + 1))
    raise SourceError(f"Failed after {retries} attempts: {last}")


def validate(payload: dict) -> None:
    """Fail fast if EDGAR changes the response structure."""
    if not isinstance(payload, dict) or "facts" not in payload or "entityName" not in payload:
        raise SourceError("Unexpected company-facts structure")
    if "us-gaap" not in payload["facts"]:
        raise SourceError("Company does not report US-GAAP XBRL facts")
