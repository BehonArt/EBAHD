# Research Round 2 - Additional Findings

**Date**: 2025-01-20 (Evening)  
**Goal**: Deeper analysis before testing

---

## 🔍 Additional Analysis Performed

### 1. Symbol Search
- **Result**: Found compression functions (LZ77, Huffman, RL)
- **Implication**: SEQ files might be compressed (need to verify)
- **Functions found**: `LZ77UnCompReadNormalWrite8bit`, `HuffUnCompReadByCallback`, etc.

### 2. SS02 Analysis
- **BPM locations**: Found at 0x0d21 and 0x00b0 (different from SS01)
- **Entry size**: 6 bytes candidate found, but times not increasing (invalid)
- **Patterns**: Strong repeating patterns with 0x9a and 0xfe bytes
- **Conclusion**: Format consistent across songs, but structure still unknown

### 3. Command-Based Decoding
- **Attempted**: Opcode + variable-length data format
- **Result**: Found 41 commands in SS01
- **Opcode 0x00**: Most common (9 times)
- **Issue**: Not definitive - could be false positives

### 4. Compression Check
- **Status**: Need to verify if SEQ files are compressed
- **Tool created**: `check_compression.py`

---

## 📊 Key Observations

### Format Characteristics
- ✅ **Header**: Consistent 128 bytes
- ✅ **BPM**: Embedded in file (location varies)
- ⚠️ **Data section**: Variable-length or command-based
- ⚠️ **Times**: NOT in sequential order
- ⚠️ **Entries**: No fixed-size structure found

### Patterns Found
- Repeating 2-byte patterns (e.g., `116f`, `12d7` in SS01)
- Strong patterns with `9a` and `fe` in SS02
- Common bytes: 0x00, 0x10, 0x17 (likely opcodes or markers)

### Compression Possibility
- Game has LZ77/Huffman decompression functions
- Need to check if SEQ files are compressed
- If compressed, need to decompress before analysis

---

## 💡 Revised Hypotheses

### Hypothesis 1: Compressed Format (NEW)
- SEQ files might be LZ77/Huffman compressed
- Need to decompress before analyzing structure
- Would explain why structure is hard to find

### Hypothesis 2: Command-Based (REINFORCED)
- Opcode + variable data
- Different commands for different operations
- Explains non-sequential times

### Hypothesis 3: Delta-Encoded (STILL POSSIBLE)
- Relative timings
- Would need base time + deltas

---

## 🎯 Next Steps

### Before Testing:
1. ✅ Check compression (tool created)
2. ⏳ If compressed: Decompress and re-analyze
3. ⏳ Search assembly for SEQ loading function
4. ⏳ Try to find format documentation online

### Testing Strategy:
1. **Safe test first**: Copy unmodified file → Rebuild → Test
2. **If successful**: Try minimal header modification
3. **If format unknown**: Continue research while testing

---

## 🛠️ Tools Created This Round

1. **`decode_command_format.py`** - Command-based decoding attempt
2. **`check_compression.py`** - Compression detection
3. **Enhanced analysis** - SS02 comparison

---

## 📝 Status Update

### Format Understanding: ~40% → ~50%
- Header: ✅ Understood
- Compression: ⏳ Checking
- Data structure: ⚠️ Still unknown (but narrowed down)

### Readiness for Testing: ✅ YES
- Can read/write files (preserving structure)
- Can rebuild ROM
- Safe to test with unmodified file

---

**Conclusion**: Ready for safe testing, but format research should continue in parallel.

