# Data cleaning report

- Source: `messy_meter_readings.csv`
- Output: `cleaned.csv`
- Rows in: 21
- Rows out: 20
- Rows flagged for review: 7

## Changes made

- Normalized 6 column names to snake_case
- Standardized 5 empty markers to blank
- Removed 1 exact duplicate rows
- Parsed 20 dates in 'reading_date' to ISO format
- Converted 3 values in 'usage' from MWh to kWh

Flagged rows are kept in the output with a `quality_flags` column
so a human can review them instead of losing data silently.
