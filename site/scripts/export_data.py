#!/usr/bin/env python3
"""Normalize data/contracts.csv into the browse page's table rows plus a
machine-readable assets/data/contracts.json. Read-only against data/ --
never edits the source CSV. Run standalone (python scripts/export_data.py)
or imported by build.py.

Schema note: fleet_size, amount_usd, amount_original, and per_drone_usd
are pure numbers in the CSV/JSON (empty string when unknown) -- no "~",
no ranges, no embedded text. Approximation and every other caveat live in
fleet_size_approx (y/n) and the free-text notes column, never inside a
numeric field.
"""
from __future__ import annotations

import csv
import html
import json
import shutil
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT.parent / "data"
OUT_DIR = ROOT / "assets" / "data"

DASH = "—"

QUALIFIER_TAG_CLASS = {
    "contract": "flag-n",
    "ceiling": "flag-unknown",
    "terminated": "flag-unknown",
    "annualized": "flag-unknown",
    "combined_scope": "flag-unknown",
    "partial_grant": "flag-unknown",
    "jointly_funded": "flag-unknown",
    "cost_evolved": "flag-unknown",
    "tender_band": "flag-unknown",
    "estimate": "flag-y",
    "market_study": "flag-unknown",
}


def read_contracts() -> list[dict]:
    path = DATA_DIR / "contracts.csv"
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for key in ("fleet_size", "amount_usd", "amount_original", "per_drone_usd"):
            r[key] = int(r[key]) if r[key] not in (None, "") else None
    return rows


def _esc(v) -> str:
    return html.escape(str(v)) if v not in (None, "") else DASH


def fmt_amount(r: dict) -> str:
    if r["currency"] == "USD":
        return f"${r['amount_usd']:,}" if r["amount_usd"] is not None else DASH
    symbol = {"AUD": "A$", "GBP": "£"}.get(r["currency"], r["currency"] + " ")
    return f"{symbol}{r['amount_original']:,}" if r["amount_original"] is not None else DASH


def fmt_fleet(r: dict) -> str:
    if r["fleet_size"] is None:
        return DASH
    prefix = "~" if r["fleet_size_approx"] == "y" else ""
    # the "~" here is a display-only glyph applied at render time -- the
    # underlying fleet_size field in the CSV/JSON stays a clean integer.
    return f"{prefix}{r['fleet_size']:,}"


def fmt_per_drone(r: dict) -> str:
    return f"${r['per_drone_usd']:,}" if r["per_drone_usd"] is not None else DASH


def render_rows(rows: list[dict]) -> str:
    out = []
    for r in rows:
        search_blob = html.escape(
            f"{r['event']} {r['location']} {r['vendor']} {r['notes']}"
        ).lower()
        tag_class = QUALIFIER_TAG_CLASS.get(r["qualifier"], "flag-unknown")
        note_attr = html.escape(r["notes"], quote=True)
        out.append(
            "  <tr data-type=\"{qualifier}\" data-search=\"{search}\">"
            "<td class=\"amount\">{fleet}</td>"
            "<td class=\"amount\">{amount}</td>"
            "<td class=\"amount\">{per_drone}</td>"
            "<td>{location}</td>"
            "<td>{date}</td>"
            "<td><span class=\"flag-pill {tag_class}\" title=\"{note}\">{qualifier_label}</span></td>"
            "<td>{vendor}</td>"
            "<td><a href=\"{url}\" target=\"_blank\" rel=\"noopener\">source</a></td>"
            "</tr>".format(
                qualifier=html.escape(r["qualifier"]),
                search=search_blob,
                fleet=fmt_fleet(r),
                amount=fmt_amount(r),
                per_drone=fmt_per_drone(r),
                location=_esc(r["location"]),
                date=_esc(r["date"]),
                tag_class=tag_class,
                note=note_attr,
                qualifier_label=html.escape(r["qualifier_label"]),
                vendor=_esc(r["vendor"]),
                url=html.escape(r["source_url"]),
            )
        )
    return "\n".join(out)


def render_type_options(rows: list[dict]) -> str:
    seen = {}
    for r in rows:
        seen.setdefault(r["qualifier"], r["qualifier_label"])
    return "\n".join(
        f'      <option value="{html.escape(code)}">{html.escape(label)}</option>'
        for code, label in sorted(seen.items(), key=lambda kv: kv[1])
    )


def data_updated() -> str:
    """Date the data last changed: the git commit date of contracts.csv,
    else the newest accessed_date in the file. Feeds the visible "Last
    updated" line, Dataset dateModified and sitemap lastmod."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "data/contracts.csv"],
                             cwd=DATA_DIR.parent, capture_output=True, text=True, timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return max(r["accessed_date"] for r in read_contracts())


def _usd(n: float) -> str:
    return f"${int(round(n)):,}"


def answer_substitutions(rows: list[dict]) -> dict:
    """The direct answer at the top of the home page, computed from the
    record's own rows so it can never drift from the data. Uses awarded
    contracts only (qualifier == "contract") for the price range, and every
    USD row with a per-drone figure for the per-drone median."""
    contracts = [r for r in rows if r["qualifier"] == "contract" and r["currency"] == "USD" and r["amount_usd"]]
    amounts = [r["amount_usd"] for r in contracts]
    fleets = [r["fleet_size"] for r in contracts if r["fleet_size"]]
    per_drone = [r["per_drone_usd"] for r in rows if r["currency"] == "USD" and r["per_drone_usd"]]
    return {
        "[[CONTRACT_N]]": str(len(contracts)),
        "[[CONTRACT_MIN]]": _usd(min(amounts)),
        "[[CONTRACT_MAX]]": _usd(max(amounts)),
        "[[CONTRACT_MEDIAN]]": _usd(statistics.median(amounts)),
        "[[FLEET_MIN]]": f"{min(fleets):,}",
        "[[FLEET_MAX]]": f"{max(fleets):,}",
        "[[PD_N]]": str(len(per_drone)),
        "[[PD_MEDIAN]]": _usd(statistics.median(per_drone)),
        "[[PD_MIN]]": _usd(min(per_drone)),
        "[[PD_MAX]]": _usd(max(per_drone)),
        "[[UPDATED]]": data_updated(),
    }


def build_substitutions() -> dict:
    rows = read_contracts()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "contracts.json").write_text(
        json.dumps(rows, indent=1), encoding="utf-8")
    shutil.copy2(DATA_DIR / "contracts.csv", OUT_DIR / "contracts.csv")
    return {
        **answer_substitutions(rows),
        "[[ROWS]]": render_rows(rows),
        "[[TYPE_OPTIONS]]": render_type_options(rows),
        "[[TOTAL]]": str(len(rows)),
    }


def main() -> None:
    subs = build_substitutions()
    print(f"exported {subs['[[TOTAL]]']} rows -> {OUT_DIR / 'contracts.json'}")


if __name__ == "__main__":
    main()
