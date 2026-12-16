# Daily fund data PoC

Refs #6. This is an offline validation foundation, not a live collector.
The two Kabu-lab pages expose different update times and formats.
Before enabling HTTP collection, verify site terms, robots policy, raw HTML
selectors, and official NAV sources. Do not bypass access restrictions.

Use explicit expected dates from a verified Japanese fund business calendar.
Page update timestamps must not be represented as individual card timestamps.
Keep forecasts and official NAVs separate. Never publish personal holdings.
Run: python -m unittest discover -s funds/tests -v

Next: source adapters, bounded retries, independent source reconciliation,
JSON evidence artifacts, then manual Actions run and scheduled parallel trial.

## HTML index NAV extraction (manual PoC)

`funds.html_rows.extract_index_nav(body, name)` locates one exact fund row
and derives current and previous NAV columns from the enclosing table's
header. It rejects missing/duplicate rows, ambiguous headers, non-numeric
NAVs and malformed table structure. An optional CI probe checks parsing
without emitting observed prices.

**Crucial limitation:** the index table does not independently establish the
per-fund basis date, whether the NAV is official/final, or when that fund's
card was updated. Do **not** adapt the parsed numbers to a dated or final
`Observation` until those fields are verified from an authoritative source.
In particular, the generic header `基準価額` is not proof of finality.
The separate innovation fund card still needs a verified selector and dated
fixture; do not reuse the index-table schema for it.
