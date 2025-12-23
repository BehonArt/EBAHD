# Breakthrough: Visible Change at Index 8 in Opcode 0x24E

**Date**: 2025-01-20  
**Status**: Major breakthrough - found first byte that causes visible note changes  
**Target**: Opcode 0x02 @ 0x24E, payload index 8

---

## 🎯 The Breakthrough

After extensive testing with single-byte mutations across multiple opcode blocks, we found **the first byte that causes a visible change** in rendered notes:

**Opcode 0x02 @ 0x24E, payload index 8**

### What Changed
- **Test ROM**: v9a (`Elite Beat Agents (SEQ Test Mod v9a).nds`)
- **Mutation**: XOR 0x01 at payload index 8
- **Original byte**: `0x02`
- **Mutated byte**: `0x03`
- **Visible effect**: The topmost "1" number circle at the end of the first chorus (around notes 20-30, "Going out of his tree" lyrics) appears to have moved downward or is loading a different texture - only the top portion is visible

---

## 📊 Context: Opcode 0x24E Structure

### Location & Size
- **File offset**: 0x24E
- **Opcode**: 0x02
- **Payload length**: 96 bytes
- **Data section start**: 0x24E + 2 = 0x250

### Structure Analysis
From `analyze_opcode_structure.py`:

- **Repeating pattern detected**: 14-byte records starting at payload offset 6
- **Number of records**: 6 records
- **Record structure** (first record example):
  ```
  Offset 6:  02 28 01 93 01 ff 04 30 9b 02 02 ad d2 10
  ```
- **Safe mutation indices**: 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29
- **Dangerous indices** (headers/lengths): 0, 1, 2, 3, 4, 5, 6, 7, 14, 28, 32, 42, 51, 56, 67, 70, 84

### Note Mapping
From `tmp_note_map.py`:
- **Notes 20-30+** are driven by opcode 0x02 @ 0x24E
- The visible change occurs at notes around #20-30 (end of first chorus)
- This matches the expected note range for this opcode

---

## 🔍 Bytes Around Index 8

### Raw Bytes
```
Payload index 7:  0x28
Payload index 8:  0x02  ← MUTATED (v9a: XOR 0x01 → 0x03)
Payload index 9:  0x93
Payload index 10: 0x01
Payload index 11: 0xFF
```

### As u16 Pairs (Little-Endian)
- **[7-8]**: `0x0228` (552 decimal) - Could be coordinate/offset
- **[8-9]**: `0x9302` (37,634 decimal) - Too large for screen coord
- **[9-10]**: `0x0193` (403 decimal) - Possible coordinate

### First Record Full Bytes (for reference)
```
Offset 6:  02 28 01 93 01 ff 04 30 9b 02 02 ad d2 10
            ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^
            0  1  2  3  4  5  6  7  8  9  10 11 12 13
```

Index 8 is the **3rd byte** of the first 14-byte record (offset 6 + 2 = index 8).

---

## 🧪 Test Results Summary

### v8 Series (Initial 0x190 mutations - no visible changes)
- **v8a-e** (indices 0, 10, 20, 40, 60): All load, no visible changes
- **v8f** (index 80): Hangs at GO (likely hit structural boundary)

### v9 Series (Safe indices in 0x24E and 0x190)
- **v9a** (0x24E index 8): ✅ **VISIBLE CHANGE** - Number "1" moved/offset
- **v9b** (0x24E index 12): Loads, no visible change
- **v9c** (0x24E index 16): Loads, no visible change
- **v9d** (0x190 index 12): Loads, no visible change
- **v9e** (0x190 index 18): Loads, no visible change

### v10 Series (Expanding around index 8 - pending test)
- **v10a** (0x24E index 7): Adjacent byte XOR 0x01
- **v10b** (0x24E index 9): Adjacent byte XOR 0x01
- **v10c** (0x24E index 8 +0x10): Add 16 to test coordinate behavior
- **v10d** (0x24E index 8 +0x01): Add 1 to test counter/index behavior

---

## 💡 Hypotheses About Index 8

### Hypothesis 1: Low Byte of Y Coordinate
- **Evidence**: u16 [7-8] = 0x0228 (552) is reasonable for a Y coordinate
- **Test**: v10c (+0x10) should move note vertically if true
- **If true**: Index 7 would be high byte, index 8 would be low byte

### Hypothesis 2: Standalone Flag/Type Byte
- **Evidence**: 0x02 → 0x03 is a small change causing texture/rendering shift
- **Test**: v10d (+0x01) should show similar effect if true
- **If true**: Could be note type, sprite index, or rendering mode

### Hypothesis 3: Part of Fixed-Point Coordinate
- **Evidence**: Small value (0x02) causing visual offset suggests fixed-point math
- **Test**: v10c (+0x10) would show non-linear movement if true
- **If true**: Could be 8.8 or 12.4 fixed-point encoding

### Hypothesis 4: Texture/Sprite Index
- **Evidence**: "Different texture loading" symptom
- **Test**: Adjacent bytes (v10a, v10b) might affect related fields
- **If true**: Could be part of sprite/animation selection

---

## 🎯 What We Need to Determine

### Immediate Questions
1. **Is index 8 standalone or part of multi-byte field?**
   - Test: Compare v10a (index 7) and v10b (index 9) results
   - If only v9a shows change → likely standalone
   - If v10a or v10b show changes → likely part of larger field

2. **Is it a coordinate or a flag/index?**
   - Test: v10c (+0x10) vs v10d (+0x01)
   - Coordinate: Should show proportional movement
   - Flag/Index: Should show discrete state changes

3. **What does the 14-byte record structure represent?**
   - Each record likely = one note or note group
   - Index 8 is at offset +2 within each record
   - Need to map all 14 bytes to understand full structure

### Next Steps (Pending v10 Results)
1. **If v10a or v10b show changes**: Expand to test full u16/u32 field
2. **If v10c shows movement**: Test larger increments to map coordinate range
3. **If v10d shows similar effect**: Likely a flag/type byte, test other values
4. **Map other record bytes**: Test indices 0-13 of the 14-byte record to find X coordinate, timing, note type, etc.

---

## 📐 14-Byte Record Structure Hypothesis

Based on the repeating pattern and index 8 being at offset +2:

```
Record structure (14 bytes):
[0-1]:   ?? ??  (Header/type?)
[2]:     0x02   (Index 8 - affects Y/texture)
[3-5]:   ?? ?? ??  (More coordinate/offset data?)
[6-13]:  ?? ?? ?? ?? ?? ?? ?? ??  (Timing, flags, paths, etc.)
```

**Index 8 is the 3rd byte** of each record, suggesting it's an early field in the note descriptor.

---

## 🔬 Technical Details

### Mutation Method
- **Tool**: `mutate_seq_byte.py`
- **Mode**: XOR 0x01 (bit flip)
- **Original**: `0x02` (00000010)
- **Mutated**: `0x03` (00000011)
- **Change**: Bit 0 flipped (LSB)

### Why This Works
- Index 8 is in a **safe mutation zone** (inside record body, not header)
- It's in the **first record** of the repeating pattern
- The mutation is **minimal** (single bit flip) but causes **visible change**
- This suggests the byte is directly used in rendering/positioning

---

## 📊 Comparison with Other Opcodes

### Why 0x24E Works But 0x190 Doesn't
- **0x190**: Has length-prefixed sub-blocks, more complex structure
- **0x24E**: Has clean 14-byte repeating records, easier to target
- **0x24E**: Drives notes 20-30+ (mid-song, easier to observe)
- **0x190**: May drive earlier notes that are harder to observe

### Why Early 0x00 Blocks Don't Work
- **0x00 @ 0x81**: Stage initialization parameters, not per-note data
- **Small edits**: Tolerated but don't affect rendering
- **Large edits**: Cause hangs (invariant violations)

---

## 🎯 Success Criteria Met

✅ **Found a byte that causes visible change**  
✅ **Mutation is safe** (doesn't hang)  
✅ **Change is observable** (note position/texture affected)  
✅ **Located in known structure** (14-byte repeating records)  
✅ **Mapped to note range** (notes 20-30+)

---

## 🚀 Next Research Phase

### Immediate (Pending v10 Results)
1. Determine if index 8 is standalone or part of multi-byte field
2. Identify field type (coordinate, flag, index, fixed-point)
3. Map the full 14-byte record structure

### Short-term
1. Find X coordinate field (likely in same record)
2. Find timing/note type fields
3. Understand how multiple records relate to multiple notes

### Long-term
1. Decode full 0x02 opcode structure
2. Map all note types (circle, slider, spinner)
3. Create encoder to convert JSON charts → SEQ format

---

## 📝 Files & Tools Used

- **SEQ File**: `rom_extract/eba/files/data/seq/SS01_n.seq_`
- **Analysis Tool**: `rom_hacking/tools/analyze_opcode_structure.py`
- **Mutation Tool**: `rom_hacking/tools/mutate_seq_byte.py`
- **Note Mapper**: `rom_hacking/tools/tmp_note_map.py`
- **Test ROMs**: v9a (breakthrough), v10a-d (pending)

---

**Status**: Major breakthrough achieved! First visible change found. Awaiting v10 test results to determine field type and expand understanding of 14-byte record structure.

**Next Session**: Analyze v10 results, map full record structure, find X coordinate field.

