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

## Merge and operation gates

PR checks are offline synthetic tests and existing regression checks. External
connectivity, robots review and HTML probes are manual workflows only. The
HTML probe requires explicit access confirmation; a schema mismatch still
fails the probe. The innovation card parser is experimental and currently
fails against the observed live schema. No collector or schedule is enabled.
See time-window-verification.md for morning/evening acceptance requirements.

### Morning probe (2026-12-18, Actions run #32)

The index table's `推定基準価額` is an estimate, separate from
`前日基準価額`; the table parser does not assign a basis date or claim finality.
The observed Innovation `暫定予想` and `最終予想` cards use the same forecast
layout. Both are parsed separately from the `確定値` card and includes its displayed month/day, NAV, previous NAV and range.
The probe checks the date against a separately reviewed 17–23 December trial
calendar (16 December is only a previous-day reference), using the
[JPX calendar](https://www.jpx.co.jp/corporate/about-jpx/calendar/index.html)
and [NYSE calendar](https://www.nyse.com/trade/hours-calendars) for this narrow
window. It is not an ongoing fund-specific calendar or independent official NAV
confirmation. Weekday forecast and evening/manual cards target the slot date;
a morning `確定値` targets the previous reviewed business day. For the
Saturday slot that means Friday final only; a future forecast is not enrolled
in the date check. An overnight delay crossing the slot date is rejected.
The All Country date comes from its exact fund card in the same response,
not the undated table row or the page timestamp. The reported figure and
previous value must match between card and row, or the basis remains unverified.
The diagnostic job fails if either basis is unverified and does not change
the reporting pipeline.
