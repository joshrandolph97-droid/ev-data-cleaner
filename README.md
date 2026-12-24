# EV / Utility Data Cleaner (portfolio sample)

A small Python CLI that turns messy CSV/Excel exports into clean,
analysis-ready data — with a written report of every change, so nothing
is altered silently.

Built as a portfolio sample for freelance data-cleaning work. The sample
data is synthetic meter readings modeled on real utility/EV datasets.

## What it does

- Normalizes column names to `snake_case`
- Trims whitespace; standardizes empty markers (`N/A`, `-`, `null`, …)
- Removes exact duplicate rows
- Parses mixed-format dates (`2026-11-01`, `11/01/2026`, `Nov 1 2026`) to ISO
- Converts MWh → kWh when a unit column is present
- Coerces numeric columns
- **Flags** rows with missing values or statistical outliers in a
  `quality_flags` column instead of deleting them
- Writes a Markdown change report alongside the cleaned file

## Usage

```bash
pip install -r requirements.txt
python clean_data.py sample_data/messy_meter_readings.csv \
    --out output/cleaned.csv --report output/report.md
```

Output on the included sample:

```
Cleaned 21 -> 20 rows (7 flagged). Wrote output/cleaned.csv and output/report.md.
```

The report documents each change (columns normalized, duplicates removed,
dates parsed, unit conversions) and the flagged rows stay in the output
for human review.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Stack

Python 3, pandas, openpyxl (Excel input).
