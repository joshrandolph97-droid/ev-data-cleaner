#!/usr/bin/env python3
"""Clean messy CSV/Excel data files and produce a change report.

Built for energy/utility-style exports (meter readings, EV registrations,
billing extracts), but works on any tabular file.

Usage:
    python clean_data.py sample_data/messy_meter_readings.csv \
        --out output/cleaned.csv --report output/report.md

What it does:
    * Normalizes column names to snake_case
    * Trims whitespace and standardizes empty markers ("N/A", "-", "null")
    * Removes exact duplicate rows
    * Parses mixed-format dates to ISO (YYYY-MM-DD)
    * Coerces numeric columns, converting MWh to kWh where a unit column exists
    * Flags (does not delete) rows with missing values or numeric outliers
    * Writes a Markdown report documenting every change made
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

EMPTY_MARKERS = {"", "n/a", "na", "null", "none", "-", "--", "unknown"}


def normalize_column(name: str) -> str:
    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)
    return name.strip("_")


def load_file(path: Path) -> pd.DataFrame:
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path, dtype=str)
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report: dict = {"rows_in": len(df), "changes": []}

    original_columns = list(df.columns)
    df.columns = [normalize_column(c) for c in df.columns]
    if original_columns != list(df.columns):
        report["changes"].append(
            f"Normalized {len(df.columns)} column names to snake_case"
        )

    # Trim strings and standardize empty markers to NaN.
    empties = 0
    for col in df.columns:
        cleaned = df[col].astype(str).str.strip()
        mask = cleaned.str.lower().isin(EMPTY_MARKERS)
        empties += int(mask.sum())
        df[col] = cleaned.mask(mask)
    if empties:
        report["changes"].append(f"Standardized {empties} empty markers to blank")

    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    removed = before - len(df)
    if removed:
        report["changes"].append(f"Removed {removed} exact duplicate rows")

    # Parse any column that looks like dates.
    for col in df.columns:
        if "date" in col or col.endswith("_at"):
            parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
            ok = int(parsed.notna().sum())
            if ok:
                df[col] = parsed.dt.strftime("%Y-%m-%d")
                report["changes"].append(
                    f"Parsed {ok} dates in '{col}' to ISO format"
                )

    # Convert MWh to kWh when a unit column sits next to a value column.
    unit_cols = [c for c in df.columns if c.endswith("_unit")]
    for unit_col in unit_cols:
        value_col = unit_col[: -len("_unit")]
        if value_col not in df.columns:
            continue
        values = pd.to_numeric(df[value_col], errors="coerce")
        is_mwh = df[unit_col].str.upper().eq("MWH")
        converted = int(is_mwh.sum())
        if converted:
            values = values.where(~is_mwh, values * 1000)
            df[value_col] = values
            df[unit_col] = df[unit_col].mask(is_mwh, "kWh")
            report["changes"].append(
                f"Converted {converted} values in '{value_col}' from MWh to kWh"
            )

    # Coerce remaining numeric-looking columns.
    for col in df.columns:
        if df[col].dtype != object:
            continue
        numeric = pd.to_numeric(df[col], errors="coerce")
        non_null = df[col].notna().sum()
        if non_null and numeric.notna().sum() == non_null:
            df[col] = numeric
            report["changes"].append(f"Converted '{col}' to numeric")

    # Flag problems instead of silently dropping rows.
    flags = pd.Series("", index=df.index, dtype=object)
    missing = df.isna().any(axis=1)
    flags = flags.mask(missing, flags + "missing_values;")
    for col in df.select_dtypes(include="number").columns:
        series = df[col].dropna()
        if len(series) < 8:
            continue
        q1, q3 = series.quantile([0.25, 0.75])
        iqr = q3 - q1
        if iqr == 0:
            continue
        outlier = (df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)
        flags = flags.mask(outlier.fillna(False), flags + f"outlier:{col};")
    df["quality_flags"] = flags.str.rstrip(";")
    report["rows_flagged"] = int((df["quality_flags"] != "").sum())
    report["rows_out"] = len(df)
    report["columns"] = list(df.columns)
    return df, report


def write_report(report: dict, source: Path, out: Path, report_path: Path) -> None:
    lines = [
        "# Data cleaning report",
        "",
        f"- Source: `{source.name}`",
        f"- Output: `{out.name}`",
        f"- Rows in: {report['rows_in']}",
        f"- Rows out: {report['rows_out']}",
        f"- Rows flagged for review: {report['rows_flagged']}",
        "",
        "## Changes made",
        "",
    ]
    lines += [f"- {change}" for change in report["changes"]] or ["- None"]
    lines += [
        "",
        "Flagged rows are kept in the output with a `quality_flags` column",
        "so a human can review them instead of losing data silently.",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path, help="CSV or Excel file to clean")
    parser.add_argument("--out", type=Path, default=Path("cleaned.csv"))
    parser.add_argument("--report", type=Path, default=Path("report.md"))
    parser.add_argument("--json", action="store_true", help="Also print report as JSON")
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"error: {args.input} not found", file=sys.stderr)
        return 1

    df, report = clean(load_file(args.input))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    write_report(report, args.input, args.out, args.report)

    print(
        f"Cleaned {report['rows_in']} -> {report['rows_out']} rows "
        f"({report['rows_flagged']} flagged). "
        f"Wrote {args.out} and {args.report}."
    )
    if args.json:
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
