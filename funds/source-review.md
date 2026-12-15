# Source review (2026-12-15)

- https://kabu-lab.com/index-fund/ : rendered page exposes a multi-fund table and individual cards. Match the exact fund, not the first price on the page.
- https://kabu-lab.com/maitsuki-bunpai/innovation-insight/ : rendered page exposes a dedicated fund card with forecast stage, basis date, previous NAV and range.
- Page timestamps are not card timestamps. A final forecast is not a confirmed NAV.
- https://kabu-lab.com/privacy/ : copyright notice restricts unauthorized reproduction. Automated access permission and redistribution permission have not been established.
- robots.txt could not be inspected through the research tool. Raw HTML selectors and direct Python HTTP behavior remain unverified.

## Gate
Do not enable scheduled collection or publish third-party data until access conditions and redistribution rights are clarified. Use synthetic fixtures for adapter development. Prefer official NAV sources for confirmed prices. No personal holdings in public code, logs or artifacts.

## Next
Confirm operator guidance, inspect permitted raw HTML, identify official NAV sources, then implement source-specific parsers with exact fund matching and fail-closed behavior. Test stale dates, missing fields, duplicate cards and final forecast vs confirmed NAV.
