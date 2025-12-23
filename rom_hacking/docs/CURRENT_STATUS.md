# Current ROM Hacking Status

**Date**: 2025-01-20 (Evening Blitz Session)  
**Goal**: Get testable ROM hack working

---

## ✅ What We've Accomplished

### Tools Created
1. **`analyze_seq_hex.py`** - Basic hex analysis
2. **`aggressive_seq_analysis.py`** - Entry size detection
3. **`find_data_patterns.py`** - Pattern recognition
4. **`basic_seq_repacker.py`** - Basic read/write (WORKING!)

### Key Findings

#### Header Structure (128 bytes)
- **Offset 0x00-0x03**: `10 85 0f 00` (1,017,104) - Unknown
- **Offset 0x04-0x07**: `05 0c 00 00` (3,077) - Unknown
- **Offset 0x40-0x43**: Timing value (1,000ms?)
- **Offset 0x50-0x53**: `88 13 00 00` (5,000ms) - **Pre-roll/offset**
- **BPM found**: 108.0 at offset 0xf5 (as int16 BE)

#### Data Section
- **Starts**: Offset 0x80 (128 bytes)
- **Size**: 2,297 bytes (for SS01_n.seq_)
- **Format**: Unknown - likely variable-length or command-based
- **No fixed-size entries** found
- **Times NOT in order** - suggests delta-encoding or commands

#### Patterns Found
- Repeating 2-byte patterns (e.g., `116f`, `12d7`)
- Common bytes: 0x00, 0x17, 0x10, 0x01, 0x02
- Possible command structure (opcode + data)

---

## 🔄 Current Capabilities

### What We CAN Do
- ✅ Read SEQ files
- ✅ Extract header information
- ✅ Find BPM in file
- ✅ Copy files (preserve structure)
- ✅ Identify key offsets

### What We CAN'T Do Yet
- ❌ Decode note entries (format unknown)
- ❌ Modify notes
- ❌ Understand data section structure
- ❌ Convert JSON ↔ SEQ

---

## 🎯 Next Steps for Testing

### Option 1: Test with Unmodified File (Safest)
1. Copy SS01_n.seq_ to patched ROM
2. Rebuild ROM with `dsrom`
3. Test in emulator
4. **Goal**: Verify our repacker preserves structure correctly

### Option 2: Minimal Modification Test
1. Modify ONE byte in data section (safe location)
2. Rebuild ROM
3. Test in emulator
4. **Goal**: See if game still loads (format validation)

### Option 3: Header Modification Test
1. Modify header value (e.g., change 5000ms to 6000ms)
2. Rebuild ROM
3. Test in emulator
4. **Goal**: Understand what header values control

---

## 🛠️ Tools Ready

### Basic Repacker
```bash
# Info
python rom_hacking/tools/basic_seq_repacker.py info <file>

# Copy (preserve structure)
python rom_hacking/tools/basic_seq_repacker.py copy <input> <output>
```

### ROM Rebuilding
```bash
# Rebuild ROM from extracted files
.\community\dsrom-windows-x86_64.exe build --rom-config "rom_extract/eba/config.yaml" --path "rom_hacking/patched_roms/Elite Beat Agents (Patched).nds"
```

---

## 📝 Format Hypotheses

### Hypothesis 1: Command-Based Format
- Opcode byte + variable-length data
- Different commands for different note types
- Explains why times aren't in order

### Hypothesis 2: Delta-Encoded
- Relative timings (delta from previous note)
- Would explain non-sequential times
- Common in rhythm games

### Hypothesis 3: Variable-Length Entries
- Different sizes for different note types
- Circles: small
- Sliders: larger
- Spinners: different size

---

## 🚀 Immediate Action Plan

1. **Test basic repacker** - Copy file and rebuild ROM
2. **Test in emulator** - Verify game loads
3. **If successful**: Try minimal modification
4. **If format still unknown**: Search decompiled code for parser
5. **Alternative**: Look for Ouendan format docs online

---

**Status**: Ready for first test! 🎯

