# EV / Utility Data Cleaner

A Python CLI that turns messy CSV and Excel exports into clean, analysis-ready data — with a written report of every change, so nothing is altered silently.

Built as a portfolio sample for freelance data-cleaning and Python automation work. The included sample data is synthetic meter readings modeled on real utility / EV datasets.

## Why this exists

Business data exports are rarely analysis-ready. Column names are inconsistent, dates arrive in mixed formats, units vary row to row, duplicates slip in, and missing values are disguised as `N/A`, `-`, or `null`.

This tool cleans those problems repeatably and documents exactly what changed. Rows that look suspicious are **flagged for human review**, not deleted silently.

## What it does

- Normalizes column names to `snake_case`
- Trims whitespace and standardizes empty markers (`N/A`, `-`, `null`, `unknown`, …)
- Removes exact duplicate rows
- Parses mixed-format dates (`2026-11-01`, `11/01/2026`, `Nov 1 2026`) to ISO `YYYY-MM-DD`
- Converts MWh → kWh when a unit column is present
- Coerces numeric columns to real numbers
- Flags rows with missing values or statistical outliers in a `quality_flags` column
- Writes a Markdown change report alongside the cleaned file
- Supports CSV and Excel (`.xlsx`, `.xls`) input

## Example

Input sample:

```csv
Meter ID, Reading Date ,Usage,Usage Unit,City,Notes
M-1003,Nov 1 2026,0.401,MWh,Tacoma,converted
M-1005,2026-11-02,N/A,kWh,Seattle,missing reading
M-1010,2026-11-05,9999.0,kWh,Seattle,suspect spike
```

Cleaned output:

```csv
meter_id,reading_date,usage,usage_unit,city,notes,quality_flags
M-1003,2026-11-01,401.0,kWh,Tacoma,converted,
M-1005,2026-11-02,,kWh,Seattle,missing reading,missing_values
M-1010,2026-11-05,9999.0,kWh,Seattle,suspect spike,outlier:usage
```

Full sample result:

```text
Cleaned 21 -> 20 rows (7 flagged). Wrote output/cleaned.csv and output/report.md.
```

## Usage

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python clean_data.py sample_data/messy_meter_readings.csv \
    --out output/cleaned.csv \
    --report output/report.md
```

Optional JSON report output:

```bash
python clean_data.py sample_data/messy_meter_readings.csv --json
```

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover column normalization, duplicate removal, empty-marker standardization, quality flags, and MWh → kWh conversion.

## Project structure

```text
ev-data-cleaner/
├── clean_data.py
├── requirements.txt
├── sample_data/
│   └── messy_meter_readings.csv
├── output/
│   ├── cleaned.csv
│   └── report.md
└── tests/
    └── test_clean_data.py
```

## Stack

- Python 3
- pandas
- openpyxl for Excel input
- unittest

## Possible client adaptations

- Scheduled cleanup of recurring exports
- Custom validation rules for a specific business
- Excel workbook output with flagged rows highlighted
- Summary dashboards or charts from cleaned data
- API or database loading after cleaning

## License

MIT
