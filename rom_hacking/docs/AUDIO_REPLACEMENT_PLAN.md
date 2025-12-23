# Audio Replacement Experiment (EBA)

Goal: safely replace one STRM segment with same-length audio to confirm format/constraints before full song swaps.

Assumptions: standard DS SDAT archive (sound_data.sdat), STRM likely ADPCM; tools: ndspy or Nitro Studio; melonDS for runtime test.

Plan:
1) Extract SDAT: locate `sound_data.sdat` (or equivalent) in the ROM, dump with ndspy/Nitro Studio.
2) Identify one song’s STRM(s): pick a track with multiple segments; note IDs/order.
3) Baseline info: record original STRM codec (PCM16 vs ADPCM), sample rate, block size, length, channel count.
4) Prepare replacement: convert source WAV → matching format/length (keep duration identical for first test); encode ADPCM if original uses it.
5) Swap only one segment first: replace one STRM in SDAT, keep others untouched.
6) Repack SDAT and rebuild ROM; keep a backup of original.
7) Test in emulator: confirm playback; note any glitches/desync. If good, proceed to replace all segments and adjust durations.
8) If desync occurs: check SDAT ID tables/pointers, alignment, and any external tables referencing STRM IDs; ensure lengths match expectations.

Notes:
- If 0x020A7380 overlay issues persist, logging `[Outer+0x4]` stays the primary debug path; audio work is parallel.
- For larger swaps later: allow duration changes, then identify where game stores per-segment timing so tables can be updated.



