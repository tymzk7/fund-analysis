# Confirmed NAV source candidates

Research 2026-12-15: broker pages were readable via web search, but not current enough for same-day reporting. Direct Python access and terms remain unverified.

- All Country: fund code 0331418A, ISIN JP90C000H1T1. Monex history: https://fund.monex.co.jp/detail-ideco/0331418A?type=list (observed Dec 11). Rakuten: https://www.rakuten-sec.co.jp/web/fund/detail/?ID=JP90C000H1T1 (observed Dec 14). Mitsubishi UFJ AM API mentioned by a third-party site; official endpoint not verified.
- Innovation forecast-distribution class: fund code 6431222B. Yahoo history https://finance.yahoo.co.jp/quote/6431222B/history (observed Dec 11). Official manager endpoint still unresolved.

Never treat these observations as current NAV. Verify source permission, exact class, raw format and expected business date before activating transport. No live requests enabled.
