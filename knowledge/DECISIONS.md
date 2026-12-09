---
generated_by: "OpenAI Codex (GPT-6; exact variant not exposed)"
timestamp: "2026-11-20T12:00:00-06:00"
---
# Day Clock decisions
## 2026-11-20
- Countdown uses the local civil clock: 86400 − (hour×3600 + minute×60 + second). At midnight it resets to 24:00:00. DST follows wall-clock changes rather than promising an elapsed 24-hour duration.
- Quarters divide the day into six-hour blocks. Hockey periods divide it into eight-hour blocks.
- Actual time formatting affects only the small clock. Countdown remains 24-hour duration.
- Six palettes use black backgrounds. Date is off by default with three optional numeric formats.
- Native vector geometry and system fonts avoid bitmap time assets. Second ticks drive the countdown; no animation timer or network access.
- Fixture overrides compile only under FIXTURE. Production symbol check rejects fixture_hour, fixture_minute, fixture_second.

## 2026-11-20 — Compact port preview
- Added Diorite (Pebble 2), Flint (Pebble 2 Duo), Basalt (Time/Steel), each 144×168. Existing Emery/Gabbro dimensions remain unchanged.
- Compact hierarchy uses Gothic18 headings, 25×30 countdown digits, 27-pixel period tabs.
- Monochrome targets draw countdown and perimeter in white; selected tabs invert to black text on white fill. Color palettes remain available for color targets.
- Local version 0.2.0 is a preview milestone; public listing stays 0.1.0 until explicit release authorization.
