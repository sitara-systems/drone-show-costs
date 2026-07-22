#!/usr/bin/env python3
"""Normalize data/contracts.csv into the browse page's table rows plus a
machine-readable assets/data/contracts.json. Read-only against data/ --
never edits the source CSV. Run standalone (python scripts/export_data.py)
or imported by build.py.
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT.parent / "data"
OUT_DIR = ROOT / "assets" / "data"

DASH = "—"

AMOUNT_TYPE_LABELS = {
    "contract": "Contract",
    "contract — later terminated": "Contract (later terminated)",
    "contract — combined scope": "Contract (combined scope)",
    "contract — jointly funded": "Contract (jointly funded)",
    "contract — cost estimate in flux": "Contract (cost in flux)",
    "grant — partial funding, not full contract value": "Partial grant",
    "public procurement tender": "Public tender",
    "reported estimate, not a contract": "Reported estimate",
    "market study — not a contract": "Market study",
}


def read_contracts() -> list[dict]:
    path = DATA_DIR / "contracts.csv"
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _esc(v) -> str:
    return html.escape(str(v)) if v not in (None, "") else DASH


def render_rows(rows: list[dict]) -> str:
    out = []
    for r in rows:
        atype = r["amount_type"]
        atype_short = atype.split(" — ")[0].split(" (")[0]
        search_blob = html.escape(
            f"{r['buyer_event']} {r['location']} {r['vendor']} {r['whats_included']}"
        ).lower()
        out.append(
            "  <tr data-type=\"{atype_code}\" data-search=\"{search}\">"
            "<td>{date}</td>"
            "<td>{buyer}</td>"
            "<td>{location}</td>"
            "<td>{fleet}</td>"
            "<td class=\"amount\">{amount}</td>"
            "<td class=\"amount\">{per_drone}</td>"
            "<td><span class=\"src-tag\">{atype_label}</span></td>"
            "<td>{vendor}</td>"
            "<td class=\"desc\">{included}</td>"
            "<td><a href=\"{url}\" target=\"_blank\" rel=\"noopener\">source</a></td>"
            "</tr>".format(
                atype_code=html.escape(atype_short.lower().replace(" ", "_")),
                search=search_blob,
                date=_esc(r["date"]),
                buyer=_esc(r["buyer_event"]),
                location=_esc(r["location"]),
                fleet=_esc(r["fleet_size"]),
                amount=_esc(r["amount_display"]),
                per_drone=_esc(r["per_drone_display"]),
                atype_label=html.escape(AMOUNT_TYPE_LABELS.get(atype, atype)),
                vendor=_esc(r["vendor"]),
                included=_esc(r["whats_included"]),
                url=html.escape(r["source_url"]),
            )
        )
    return "\n".join(out)


def render_type_options(rows: list[dict]) -> str:
    codes = sorted({r["amount_type"].split(" — ")[0].split(" (")[0].lower().replace(" ", "_") for r in rows})
    label_by_code = {}
    for r in rows:
        atype = r["amount_type"]
        code = atype.split(" — ")[0].split(" (")[0].lower().replace(" ", "_")
        label_by_code[code] = AMOUNT_TYPE_LABELS.get(atype, atype).split(" (")[0]
    return "\n".join(
        f'      <option value="{c}">{html.escape(label_by_code.get(c, c))}</option>' for c in codes
    )


def build_substitutions() -> dict:
    rows = read_contracts()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "contracts.json").write_text(
        json.dumps(rows, indent=1), encoding="utf-8")
    return {
        "[[ROWS]]": render_rows(rows),
        "[[TYPE_OPTIONS]]": render_type_options(rows),
        "[[TOTAL]]": str(len(rows)),
    }


def main() -> None:
    subs = build_substitutions()
    print(f"exported {subs['[[TOTAL]]']} rows -> {OUT_DIR / 'contracts.json'}")


if __name__ == "__main__":
    main()
