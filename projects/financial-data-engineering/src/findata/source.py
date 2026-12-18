"""Extract: download observations from the Bank of Canada Valet API.

Source: Bank of Canada (https://www.bankofcanada.ca/valet/). Reuse is permitted with
attribution (https://www.bankofcanada.ca/terms/). Exchange rates are indicative only.

Engineering points:
- Network failures are normal, so requests are retried with exponential backoff.
- A timeout stops a hung connection from freezing the whole pipeline.
- The response is checked for the expected structure before anything uses it:
  an API that silently changes its format must fail loudly, not load garbage.
"""

import json
import time
import urllib.error
import urllib.request

BASE_URL = "https://www.bankofcanada.ca/valet/observations/{series}/json"

# Series loaded by this pipeline: id -> (short name, unit)
SERIES = {
    "FXUSDCAD": ("USD/CAD exchange rate", "CAD per USD"),
    "FXEURCAD": ("EUR/CAD exchange rate", "CAD per EUR"),
    "FXGBPCAD": ("GBP/CAD exchange rate", "CAD per GBP"),
    "V39079": ("Bank of Canada policy rate (target overnight)", "percent"),
    "BD.CDN.2YR.DQ.YLD": ("Government of Canada 2-year benchmark yield", "percent"),
    "BD.CDN.10YR.DQ.YLD": ("Government of Canada 10-year benchmark yield", "percent"),
}


class SourceError(RuntimeError):
    """The source could not be read or returned something unexpected."""


def fetch(series: list, start_date: str, retries: int = 3, timeout: float = 20.0,
          opener=urllib.request.urlopen, sleep=time.sleep) -> dict:
    """Download observations for `series` from `start_date` (YYYY-MM-DD). Returns the parsed JSON."""
    url = BASE_URL.format(series=",".join(series)) + f"?start_date={start_date}"
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            with opener(url, timeout=timeout) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            validate_payload(payload, series)
            return payload
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, SourceError) as exc:
            last_error = exc
            if attempt < retries:
                sleep(2 ** attempt)              # 2s, 4s, ... backoff before retrying
    raise SourceError(f"Valet request failed after {retries} attempts: {last_error}")


def validate_payload(payload: dict, series: list) -> None:
    """Fail fast if the response does not have the structure we rely on."""
    if not isinstance(payload, dict) or "observations" not in payload or "seriesDetail" not in payload:
        raise SourceError("Unexpected response: missing 'observations' or 'seriesDetail'")
    missing = [s for s in series if s not in payload["seriesDetail"]]
    if missing:
        raise SourceError(f"Series not returned by the source: {missing}")
