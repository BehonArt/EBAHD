# EBA Decompilation Summary

**Date**: 2025-01-20  
**Status**: ✅ ARM9 disassembled, ready for analysis

---

## ✅ What We've Accomplished

### 1. ROM Extraction
- **Location**: `rom_extract/eba/`
- **Files Extracted**: 21,098 files
- **Chart Files Found**: `data/seq/*.seq_` (172 sequence files)
- **Audio Files**: `data/bgm/` and `data/sdat/`

### 2. Decompilation
- **ARM9 Disassembly**: `decompiled/arm9/asm/main_5.s` (4.8 MB, 208,516 lines)
- **ARM9 ITCM**: `decompiled/arm9/asm/itcm_0.s` (10.36 KB)
- **ARM9 DTCM**: `decompiled/arm9/asm/dtcm_1.s` (0.7 KB)
- **Config Files**: `decompiled/arm9/config.yaml` and related symbol/reloc files

### 3. ARM7 Status
- **⚠️ IMPORTANT**: ARM7 was NOT properly disassembled - the output was identical to ARM9 (tool issue)
- **ARM7 Binary**: Different from ARM9 (verified via MD5 hash)
- **ARM7 Binary Size**: 165 KB (much smaller than ARM9's 761 KB)
- **ARM7 Base Address**: 0x02380000 (different from ARM9's 0x02000000)
- **ARM7 Typically Handles**: Audio, input, system functions
- **Chart Loading**: Most likely in ARM9 (main game logic)
- **Action Taken**: Removed incorrect ARM7 disassembly to avoid confusion
- **Note**: For now, focus on ARM9 only - ARM7 can be handled separately later if needed

---

## 📊 File Structure

```
decompiled/
└── arm9/                  (ONLY ARM9 - ARM7 removed due to incorrect disassembly)
    ├── asm/
    │   ├── main_5.s      (4.8 MB - main ARM9 code)
    │   ├── itcm_0.s      (10 KB - instruction cache)
    │   └── dtcm_1.s      (0.7 KB - data cache)
    ├── config.yaml
    ├── symbols.txt       (376 KB - function/variable names)
    └── relocs.txt        (1.1 MB - relocation data)
```

---

## 🔍 Current Analysis Status

### What We've Searched For:
- ❌ `.seq` / `seq_` / `sequence` strings - Not found (likely in data sections)
- ❌ `data/seq` / `files/seq` paths - Not found
- ❌ Direct timing constants (50, 100, 150) - Found as random bytes, not meaningful

### Why Strings Aren't Found:
- Assembly code doesn't contain string literals directly
- File paths and strings are stored in data sections
- Need to search binary data or use hex editor

---

## 🎯 Next Steps for Chart Format Discovery

### Option 1: Binary Analysis (Recommended)
**Use hex editor (HxD) to:**
1. Search ROM binary for `.seq` string
2. Find file loading functions
3. Trace data flow from file load to chart parsing

**Tools Needed:**
- HxD (you have it installed)
- Python script to search binary for patterns

### Option 2: Symbol Analysis
**Examine `decompiled/arm9/symbols.txt`:**
1. Look for function names related to:
   - File loading
   - Chart/sequence parsing
   - Note processing
   - Timing calculations

**Search for:**
- `load`, `read`, `parse`, `chart`, `note`, `seq`, `timing`, `judge`

### Option 3: Compare Multiple SEQ Files
**Pattern Recognition:**
1. Hex compare SS01_n.seq_ vs SS02_n.seq_
2. Identify common structure
3. Map fields to known values (BPM, note count, etc.)

**Tools:**
- HxD (compare files)
- Python script for automated comparison

### Option 4: Decompiler Output Analysis
**Search assembly code for:**
1. File I/O patterns (file open, read, close)
2. Memory allocation patterns
3. Loop structures that might process note arrays
4. Function calls that might parse data

---

## 📝 Key Files for Analysis

### Chart Files (Ready to Analyze)
- `rom_extract/eba/files/data/seq/SS01_n.seq_` (2.4 KB)
- `rom_extract/eba/files/data/seq/SS02_n.seq_` (6.0 KB)
- `rom_extract/eba/files/data/seq/SS12_n.seq_` (11.5 KB - largest)

### Disassembly (Ready to Search)
- `decompiled/arm9/asm/main_5.s` (main game code)
- `decompiled/arm9/symbols.txt` (function names)

### Binary (For Hex Analysis)
- `reference/roms/Elite Beat Agents.nds` (original ROM)
- `rom_extract/eba/arm9/arm9.bin` (extracted ARM9 binary)

---

## 🛠️ Tools Available

### Already Have:
- ✅ `dsrom` - ROM extraction (used)
- ✅ `dsd` - Decompilation (used)
- ✅ HxD - Hex editor (installed)
- ✅ Python analysis scripts (created)

### Could Add:
- **Ghidra** - Advanced decompiler (optional, learning curve)
- **010 Editor** - Advanced hex editor with templates (optional)
- **objdiff** - Binary diffing (if doing matching builds)

---

## 💡 Recommended Immediate Actions

### 1. Search Symbols File (Quick)
```powershell
Select-String -Path "decompiled/arm9/symbols.txt" -Pattern "load|read|parse|chart|note|seq" -CaseSensitive:$false
```

### 2. Hex Search ROM for String (Quick)
- Open ROM in HxD
- Search for: `.seq` or `seq_` or `data/seq`
- Note offset where found

### 3. Compare SEQ Files (Medium)
- Open SS01_n.seq_ and SS02_n.seq_ in HxD
- Compare structure
- Look for patterns

### 4. Create SEQ Parser (Advanced)
- Based on findings, create Python parser
- Convert between EBA format and your JSON format

---

## 📚 Related Documents

- **ROM Extraction Results**: (was deleted, but info is here)
- **ROM Hacking Plan**: `docs/ROM_HACKING_PLAN.md`
- **Timing Research**: `docs/TIMING_FORMULA_RESEARCH.md`

---

## 🎯 Success Criteria

### Chart Format Understood When:
- [ ] File structure mapped (header, note entries, etc.)
- [ ] Fields identified (time, position, type)
- [ ] Conversion tool created (EBA ↔ JSON)
- [ ] ROM patching tested (replace chart, test in emulator)

### Timing Formulas Found When:
- [ ] Timing windows identified (Perfect/Great/Good thresholds)
- [ ] Approach circle formula found
- [ ] Score calculation understood
- [ ] Constants documented

---

**Status**: Decompilation complete, ready for deeper analysis! 🚀

**Next Session**: Start with symbol file search and hex analysis of SEQ files.

