# HxD Analysis Guide for SEQ Files

**Target File**: `SS01_n.seq_` (Walkie Talkie Man, Normal difficulty)  
**File Size**: 2,425 bytes (2.37 KB)

---

## 🎯 What to Look For in HxD

### 1. File Header (First 128 bytes)

**Location**: Offset 0x00 to 0x7F

**What to check**:
- First 4 bytes: `10 85 0f 00` - Could be:
  - File size (but doesn't match 2425)
  - Magic number/signature
  - Note count or metadata
- Look for:
  - BPM value (108.0 as float = `42 d8 00 00` in little-endian)
  - Note count (estimated ~252 notes)
  - Version number
  - Flags or settings

**Current findings**:
```
Offset 0x00: 10 85 0f 00  (1017104 as uint32 - doesn't match file size)
Offset 0x04: 05 0c 00 00  (3077)
Offset 0x50: 88 13 00 00  (5000 as uint32 - 5 seconds? Pre-roll?)
```

### 2. Data Section (After Header)

**Location**: Offset 0x80 onwards

**What to look for**:
- Repeating patterns (note entries)
- Increasing time values (notes in chronological order)
- Coordinate pairs (x, y) in valid DS screen range (0-255, 0-191)
- Note type indicators

**Patterns to try**:
- 8-byte entries: `[time:4][x:2][y:2]`
- 12-byte entries: `[time:4][x:2][y:2][type:1][flags:3]`
- 16-byte entries: `[time:4][x:2][y:2][type:1][flags:1][extra:8]`

### 3. Known Values to Search For

**BPM (108.0)**:
- As float (LE): `42 d8 00 00`
- As float (BE): `00 00 d8 42`
- As integer: `6c` (108 decimal)

**Timing Values**:
- 5000 ms (5 seconds): `88 13 00 00` (LE) - Found at offset 0x50!
- 1000 ms: `e8 03 00 00` (LE)
- 2000 ms: `d0 07 00 00` (LE)

**Coordinates**:
- Look for pairs of bytes in range 0x00-0xFF (x) and 0x00-0xBF (y)
- DS screen: 256x192 pixels

### 4. Comparison with SS02_n.seq_

**Key differences to find**:
- Header differences (if any)
- Different note counts
- Different timing values
- Different structure (if format varies by song)

**Steps**:
1. Open both files in HxD
2. Use "Compare" feature or side-by-side windows
3. Look for:
   - Same header structure (likely)
   - Different data section (different notes)
   - Size differences (SS02 is 6KB vs SS01's 2.4KB)

---

## 🔍 HxD Search Tips

### Search for Specific Values

1. **Search for BPM (108)**:
   - Edit → Find
   - Hex-values: `42 d8 00 00` or `6c`
   - Search direction: All

2. **Search for Timing (5000ms)**:
   - Hex-values: `88 13 00 00`
   - This appears at offset 0x50 in SS01

3. **Search for Coordinates**:
   - Look for byte pairs where:
     - First byte: 0x00-0xFF (x coordinate)
     - Second byte: 0x00-0xBF (y coordinate)

### Pattern Recognition

**Look for repeating structures**:
- If notes are 12 bytes each, you should see patterns every 12 bytes
- Time values should increase
- Coordinates should be in valid screen range

**Example pattern to look for**:
```
Offset 0x80: [time1:4][x1:2][y1:2][type1:1][...]
Offset 0x8C: [time2:4][x2:2][y2:2][type2:1][...]
Offset 0x98: [time3:4][x3:2][y3:2][type3:1][...]
```

---

## 📊 Current Observations

### Header (First 128 bytes)
- Offset 0x00-0x03: `10 85 0f 00` - Unknown (not file size)
- Offset 0x50-0x53: `88 13 00 00` - 5000 (5 seconds) - Likely pre-roll/offset
- Offset 0x40-0x43: `27 e8 03 00` - 1000 (1 second) - Another timing value?

### Data Section (0x80+)
- No obvious repeating patterns found yet
- May need to understand format better
- Could be variable-length entries
- Could have different structure (not simple array)

---

## 🎯 Next Steps

1. **Open SS01_n.seq_ in HxD**
2. **Navigate to offset 0x50** - Check the 5000ms value
3. **Navigate to offset 0x80** - Start of data section
4. **Look for patterns** - Try different entry sizes
5. **Compare with SS02** - Open both side-by-side
6. **Search for known values** - BPM, timing, coordinates

---

## 💡 Tips

- **Use HxD's "Go to Offset"** (Ctrl+G) to jump to specific locations
- **Use "Select Block"** to highlight sections
- **Use "Compare"** feature to diff two files
- **Bookmark interesting offsets** for reference
- **Export hex dump** if you want to analyze in Python

---

## 📝 Document Your Findings

As you find things in HxD, note:
- Offset locations
- Values found
- Patterns identified
- Questions/uncertainties

This will help build the format specification!

