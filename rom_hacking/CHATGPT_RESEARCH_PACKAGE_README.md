# Elite Beat Agents SEQ Format Research Package

**Purpose**: This package contains all research materials, tools, and test results for reverse engineering the SEQ (sequence/chart) file format used in Elite Beat Agents (Nintendo DS).

**Current Understanding**: ~75% - We can decode timing and opcode structure, but coordinate encoding and note type identification remain unresolved.

---

## 📁 Package Contents

### SEQ Files (Binary Chart Data)
Located in: `rom_extract/eba/files/data/seq/`

- **`SS01_e.seq_`** - Walkie Talkie Man, Easy difficulty (2,131 bytes)
- **`SS01_n.seq_`** - Walkie Talkie Man, Normal difficulty (2,425 bytes) - **PRIMARY TARGET**
- **`SS01_h.seq_`** - Walkie Talkie Man, Hard difficulty (5,591 bytes)
- **`SS01_x.seq_`** - Walkie Talkie Man, Insane difficulty (5,734 bytes)

**Format**: Binary files with 128-byte header + variable-length data section containing delta-encoded timing and opcode-based note structures.

---

### Decoded Data
- **`SS01_n_decoded.json`** - Complete decoded output from `complete_seq_decoder.py` for SS01_n.seq_
  - Contains: 501 decoded notes with timing, coordinates (where found), and metadata
  - Useful for: Understanding current decoding capabilities and limitations

---

### Documentation Files
Located in: `rom_hacking/docs/`

1. **`SEQ_FORMAT_SPECIFICATION.md`** - Complete format specification (75% complete)
   - Header structure, timing format, opcode structure
   - Current understanding and known limitations
   - **READ THIS FIRST** for format overview

2. **`SEQ_75_PERCENT_SUMMARY.md`** - Achievement summary
   - What we've accomplished, key discoveries
   - Progress metrics and next steps

3. **`100_PERCENT_ROADMAP.md`** - Path to complete understanding
   - What we know vs. what we need to discover
   - Testing strategy and success criteria

4. **`INITIAL_FINDINGS.md`** - Early analysis results
   - Header breakdown, key offsets, initial hypotheses
   - Delta-encoded timing discovery

5. **`HXD_ANALYSIS_GUIDE.md`** - Manual hex analysis guide
   - How to use HxD for SEQ analysis
   - Pattern recognition strategies

6. **`ROM_HACKING_PLAN.md`** - Overall ROM hacking strategy
   - Feasibility analysis, reverse engineering approach
   - Integration with remaster project

7. **`WHY_DS_HACKING_IS_EASIER.md`** - Context on DS ROM hacking
   - Why DS format is more accessible than other platforms
   - Tools and techniques overview

---

### Analysis Tools (Python Scripts)
Located in: `rom_hacking/tools/`

1. **`tmp_note_map.py`** - Maps notes to preceding opcodes
   - Usage: `python tmp_note_map.py`
   - Output: Shows which opcode drives each note (first 30 notes)
   - Key finding: Notes 2-6 map to opcode 0x00 @0x81, notes 10-30 map to 0x02 blocks

2. **`diff_seq_first_opcode.py`** - Compares first opcode across difficulties
   - Usage: `python diff_seq_first_opcode.py`
   - Output: Header and first opcode differences between e/n/h/x
   - Key finding: First opcode structure varies significantly by difficulty

3. **`scan_opcode_coords.py`** - Scans opcode payloads for coordinate-like pairs
   - Usage: `python scan_opcode_coords.py`
   - Output: Lists all u16 pairs that could be (x,y) coordinates
   - Key finding: Only opcode 0x81 contains coord-like pairs (3 found)

4. **`mutate_seq_byte.py`** - Safe single-byte mutation tool
   - Usage: `python mutate_seq_byte.py --seq <file> --op-offset <hex> --payload-index <n> --mode xor --value 0x01 --out <file>`
   - Purpose: Flip single bits in opcode payloads for testing
   - Used to: Build v8a-v8f test ROMs (single-byte mutations in 0x02 block)

**Additional Tools** (not included but available):
- `complete_seq_decoder.py` - Full format decoder
- `refined_seq_decoder.py` - Opcode-aware decoder
- `decode_delta_times.py` - Time extraction
- `map_opcodes_to_notes.py` - Opcode analysis
- Various other analysis scripts

---

### Test ROMs (Patched Builds)
Located in: `rom_hacking/patched_roms/`

**Control/Working Builds:**
- **`Elite Beat Agents (Control).nds`** - Unmodified baseline (128 MB)
- **`Elite Beat Agents (SEQ Test Mod v2).nds`** - Small Y coordinate change (works, no visible effect)
- **`Elite Beat Agents (SEQ Test Mod v6a/b/c).nds`** - Incremental Y changes (all work, no visible effect)
- **`Elite Beat Agents (SEQ Test Mod v7a/b).nds`** - X/Y coordinate changes in first opcode (work, no visible effect)

**Hanging Builds (for reference):**
- **`Elite Beat Agents (SEQ Test Mod v3).nds`** - Large coordinate shift (hangs at GO)
- **`Elite Beat Agents (SEQ Test Mod v5).nds`** - Opcode 0x164 payload edit (hangs at GO)

**Current Test Series:**
- **`Elite Beat Agents (SEQ Test Mod v8a-f).nds`** - Single-byte mutations in opcode 0x02 @0x190
  - Each flips one bit at payload indices: 0, 10, 20, 40, 60, 80
  - **Status**: Awaiting test results

---

## 🔍 Key Findings Summary

### What We Know ✅
- **Header**: 128 bytes, constant at 0x04 = 3077, pre-roll at 0x50
- **Timing**: Delta-encoded uint8 from base time (pre-roll)
- **Structure**: Hybrid format - delta times + opcode blocks
- **Opcodes**: Format is `[opcode:1][length:1][payload:variable]`
- **Common opcodes**: 0x00 (most common), 0x01, 0x02, 0x10, 0x40

### What We're Learning ⚠️
- **Early 0x00 blocks**: Likely stage initialization parameters, not per-note coords
- **0x02 blocks**: Drive many notes (10-30+) but structure unclear
- **Coordinate encoding**: Not simple (x,y) pairs - may be packed/fixed-point/indices
- **Note types**: Circle vs slider vs spinner encoding unknown

### Critical Observations
- **Small edits work** (v2, v6a-c, v7a-b all load fine)
- **Large edits hang** (v3, v5 hang at "GO!" screen)
- **No visible changes** from early opcode edits (suggests they're not rendered coords)
- **Hang symptom**: Occurs during stage-init → first tick transition (invariant violation)

---

## 🎯 Current Research Focus

### Active Testing
- **v8a-f series**: Single-byte mutations in opcode 0x02 @0x190
- **Goal**: Find any byte that causes visible change without hang
- **Method**: Binary search through payload, one bit flip at a time

### Next Steps (Pending Results)
1. If v8 series shows changes: Expand mutations around sensitive bytes
2. If v8 series shows nothing: Try next 0x02 block (0x1f8 or 0x24e)
3. Alternative: Test fixed-point encoding (+0x0100, +0x0010)
4. Alternative: Cross-reference with remaster JSON chart positions

---

## 🛠️ How to Use This Package

### For Analysis
1. Read `SEQ_FORMAT_SPECIFICATION.md` for format overview
2. Use tools to analyze SEQ files:
   ```bash
   python tmp_note_map.py                    # Map notes to opcodes
   python diff_seq_first_opcode.py            # Compare difficulties
   python scan_opcode_coords.py               # Find coord candidates
   ```
3. Examine `SS01_n_decoded.json` for decoded structure

### For Testing
1. Use `mutate_seq_byte.py` to create test modifications:
   ```bash
   python mutate_seq_byte.py --seq SS01_n.seq_ --op-offset 0x190 --payload-index 20 --mode xor --value 0x01 --out SS01_n_test.seq_
   ```
2. Rebuild ROM with modified SEQ file
3. Test in MelonDS emulator
4. Document results (hang/load, visible changes)

### For Understanding
- Compare SEQ files across difficulties to see what changes
- Cross-reference decoded notes with known chart data
- Analyze opcode payload patterns for structure hints

---

## 📊 File Format Quick Reference

### Header (128 bytes)
- `0x00-0x03`: Data size indicator (~400× file size)
- `0x04-0x07`: Format version (3077 - CONSTANT)
- `0x40-0x43`: Timing/metadata (unknown)
- `0x50-0x53`: Pre-roll time (5000ms for Normal)

### Data Section (starts at 0x80)
- **Delta-encoded times**: uint8 increments from pre-roll
- **Opcode blocks**: `[opcode][length][payload]`
- **Interleaved**: Times and opcodes mixed together

### Opcode Structure
- **0x00**: Most common, variable length (7-53 bytes)
- **0x01**: Medium frequency, variable length (1-60 bytes)
- **0x02**: Large blocks (77-99 bytes), drive many notes
- **0x10**: Control sequences (25-79 bytes)
- **0x40**: Extended data (3-48 bytes)

---

## ⚠️ Important Notes

- **All SEQ files are binary** - use hex editor or Python tools to examine
- **Test ROMs are 128 MB each** - large but necessary for testing
- **Hanging ROMs are included** - for reference on what NOT to do
- **Tools require Python 3** - pathlib, struct modules used
- **ROM rebuilding** - Uses `dsrom-windows-x86_64.exe` (not included)

---

## 📝 Research Status

**Overall Progress**: 75% understanding

- Header: 90% ✅
- Timing: 80% ✅
- Coordinates: 60% ⚠️
- Opcodes: 70% ⚠️
- Note Types: 30% ⚠️
- Sliders/Spinners: 20% ⚠️

**Current Blocker**: Cannot reliably identify which bytes control rendered note positions. Early opcode edits don't affect visuals, suggesting coordinates are encoded differently than expected.

**Next Breakthrough Needed**: Find at least one byte in 0x02 blocks that causes visible change when mutated.

---

**Package Created**: 2025-01-20  
**Last Updated**: After v8 series test ROMs built  
**Research Session**: Intensive SEQ format reverse engineering

