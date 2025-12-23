# Initial SEQ File Analysis Findings

**Date**: 2025-01-20  
**Files Analyzed**: SS01_n.seq_ (Walkie Talkie Man), SS02_n.seq_ (I Was Born to Love You)

---

## 📊 File Comparison Results

### Headers
- **Almost identical** - Only 1 byte difference at offset 0x01
- **Same structure** - Suggests consistent format across songs
- **Size**: 128 bytes (0x00-0x7F)

### File Sizes
- **SS01_n.seq_**: 2,425 bytes (2.37 KB)
- **SS02_n.seq_**: 6,182 bytes (6.04 KB)
- **Difference**: SS02 is 2.5x larger (more notes)

### Data Sections
- **Start**: Offset 0x80 (128 bytes)
- **Different content** - As expected (different songs, different notes)
- **Same structure** - Likely same entry format

---

## 🔍 Key Observations

### Header Values (SS01_n.seq_)

**Offset 0x00-0x03**: `10 85 0f 00`
- As uint32 (LE): 1,017,104
- Not file size (file is 2,425 bytes)
- Could be: note count, magic number, or metadata

**Offset 0x50-0x53**: `88 13 00 00`
- As uint32 (LE): 5,000
- **Likely**: Pre-roll time (5 seconds before first note)
- Or: Audio offset/sync value

**Offset 0x40-0x43**: `27 e8 03 00`
- As uint32 (LE): 1,000
- **Likely**: Another timing value (1 second)

**Offset 0x04-0x07**: `05 0c 00 00`
- As uint32 (LE): 3,077
- Unknown purpose

### Data Section (Offset 0x80+)

**No obvious fixed-size entries found yet**
- Could be variable-length entries
- Could have complex structure
- Need more analysis

**Patterns to investigate**:
- Look for increasing time values
- Look for coordinate pairs (x, y)
- Look for note type indicators

---

## 🎯 Next Steps for HxD Analysis

### 1. Open SS01_n.seq_ in HxD
- File: `rom_extract/eba/files/data/seq/SS01_n.seq_`

### 2. Key Locations to Check

**Offset 0x00**: Header start
- First 4 bytes: `10 85 0f 00`
- Could be note count or metadata

**Offset 0x50**: Timing value
- `88 13 00 00` = 5000 (5 seconds)
- Likely pre-roll or offset

**Offset 0x80**: Data section start
- Where note entries likely begin
- Look for patterns here

### 3. Search For

**BPM (108.0)**:
- Hex: `42 d8 00 00` (float, little-endian)
- Or: `6c` (integer 108)

**Timing values**:
- `88 13 00 00` (5000ms) - Found at 0x50
- `e8 03 00 00` (1000ms)
- `d0 07 00 00` (2000ms)

**Coordinates**:
- Look for byte pairs in range:
  - X: 0x00-0xFF (0-255)
  - Y: 0x00-0xBF (0-191)

### 4. Compare with SS02

**Open both files side-by-side**:
- SS01_n.seq_ (2.4 KB)
- SS02_n.seq_ (6.0 KB)

**Look for**:
- Same header structure (confirmed - almost identical)
- Different data (different notes)
- Size correlation with note count

---

## 💡 Hypotheses

### Header Structure (128 bytes)
```
Offset 0x00-0x03: Unknown (1,017,104) - Maybe note count or metadata?
Offset 0x04-0x07: Unknown (3,077)
Offset 0x40-0x43: Timing value (1,000ms)
Offset 0x50-0x53: Pre-roll/offset (5,000ms)
Offset 0x80+:     Note data section
```

### Note Entry Format (Unknown)
- Could be fixed-size (8, 12, 16, 20 bytes?)
- Could be variable-size
- Likely contains: time, x, y, type, flags

### BPM Storage
- Not found in header yet
- Might be in separate file
- Might be calculated from note timing
- Might be in audio file metadata

---

## 📝 Questions to Answer

1. **What is offset 0x00-0x03?** (1,017,104 - doesn't match file size or note count)
2. **Is 5000ms at 0x50 the pre-roll time?**
3. **What is the note entry format?**
4. **Where is BPM stored?** (108.0 for Walkie Talkie Man)
5. **How are sliders encoded?**
6. **How are spinners encoded?**

---

## 🛠️ Tools Created

- `rom_hacking/tools/analyze_seq_hex.py` - Hex analysis tool
- `rom_hacking/docs/HXD_ANALYSIS_GUIDE.md` - HxD usage guide

---

**Status**: Ready for manual HxD analysis! 🚀

**Next**: Open SS01_n.seq_ in HxD and investigate the findings above.

