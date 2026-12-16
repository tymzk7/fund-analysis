# Time-window verification

All times JST. These are sampling windows, not verified source update times.
Use the manual Fund HTML probe only after confirming access is permitted.
Do not enable recurring HTTP collection until the source access gate is resolved.
GitHub workflow_dispatch requires the workflow to exist on the default branch;
the draft branch alone does not establish that manual dispatch is available.

| Window | Required observation |
| --- | --- |
| Weekday 08:00 | Latest final NAV and any explicitly dated forecast; distinguish速報/暫定/最終予想 |
| Weekday 12:00 | Forecast availability and stage changes |
| Weekday 16:00 | Forecast or final as actually labelled |
| Weekday 18:00 | Final transition or explicit pending state |
| Weekday 21:00 | Final NAV for expected business date or fail closed |
| Saturday 08:00 | Friday final NAV; forecast only if explicitly dated |

For each fund record JST probe time, schema match, stage, presence of basis date,
previous NAV and range, and validation outcome. Do not log live numeric values,
raw HTML or holdings publicly. Missing forecast is not evidence of a final NAV.
A successful HTTP request or DOM inspection is not a successful extraction.
Require independently verified expected business date and finality before
publishing a final observation. Morning and evening must both pass before
starting the 20-run parallel acceptance trial.

Current status: night index NAV column extraction verified; dated card extraction
and morning schemas not yet verified. No acceptance window is marked passed
solely on the basis of synthetic tests.
