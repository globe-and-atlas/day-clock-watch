---
generated_by: "OpenAI Codex (GPT-6; exact variant not exposed)"
timestamp: "2026-11-20T12:00:00-06:00"
---
# Day Clock
A scoreboard for the day. The large display shows hours and minutes until midnight; seconds count down below. At midnight it starts at 24:00:00. Four quarters divide the local civil day into six-hour blocks; hockey uses three eight-hour blocks. DST follows the watch civil clock.

Six palettes, actual time in watch-default/12/24-hour format, optional numeric dates. Time 2, Round 2, Pebble 2, Pebble 2 Duo, and Time/Time Steel. Second tick updates the display; no phone or network service.

Build: `python3 execution/build.py`.
Native QA: `python3 execution/build.py --fixture` then `python3 execution/capture_native.py`.
Production: `dist/Day-Clock-0.2.0.pbw`. Fixture is isolated in `.tmp/fixture.pbw`.

Compact native QA: `python3 execution/capture_native.py --compact`. Native screenshots are stored under `.tmp/native/` with platform prefixes.
