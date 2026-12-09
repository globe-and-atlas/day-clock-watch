---
generated_by: "OpenAI Codex (GPT-6; exact variant not exposed)"
timestamp: "2026-11-20T12:00:00-06:00"
---
# Errors
## 2026-11-20 — Numeric settings tuples
Cause: treating every integer AppMessage tuple as int32 can misread short values.
Fix: decode signed/unsigned values by tuple length before range checking and persistence. Native persistence passes for both platforms.
SDK CLI also writes settings and pending analytics outside workspace; use authorized tool execution for builds and native screenshots.

## 2026-11-20 — Diorite isolated emulator flash attachment
Cause: treating legacy Diorite as a new board failed: `pebble-diorite` is not a supported machine. Using the correct `pebble-silk-bb` with a generic `-drive if=mtd` then timed out on WatchVersion.
Fix: match SDK arguments exactly: `-machine pebble-silk-bb -cpu cortex-m4 -mtdblock <private-flash>`. Probe installation succeeded. Also wait two seconds after serial bind before connecting: the listening socket opens before the legacy firmware protocol is ready. Basalt uses `pebble-snowy-bb` and `-drive if=none,id=spi-flash,format=raw,file=<private-flash>`. New Flint retains `pebble-flint` and `-drive if=mtd`.

## 2026-11-21 — Store PNG density metadata
The store re-encodes uploaded PNGs with72.009 DPI density metadata, so file SHA differs even when144×168 native RGBA pixels match exactly. Nine Day Clock PNGs exhibited this. Release verifier retains exact-byte checks for preserved GIFs and PBW; new PNGs require exact dimensions, frame count, and RGBA bytes, recording both source and public SHA256. No reupload required.
