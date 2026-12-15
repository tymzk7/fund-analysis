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
