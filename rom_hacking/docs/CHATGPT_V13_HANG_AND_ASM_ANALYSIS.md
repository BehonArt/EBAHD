# ChatGPT Analysis Request: v13 Hang & Assembly Analysis

**Date**: 2025-01-20  
**Status**: Critical hang issue - need theoretical guidance  
**Context**: All v13 ROMs hang at "GO" screen despite minimal 1-byte changes

---

## 🚨 Critical Finding: v13 Hang Contradiction

### The Problem

**v13 Test**: Mutated only **payload index 8** in the first opcode (opcode `0x02` at file offset `0x24E`).

**Previous Understanding**: Index 8 was thought to be a "safe" field (enum/flag) that only affected rendering (numeral clipping/variant).

**v13 Results**: **ALL variants hang at "GO" screen** - the game freezes right after the "GO!" text appears, before any notes render.

**Contradiction**: 
- Earlier tests (v2, v10) with index 8 mutations **worked** (game loaded, notes appeared)
- v13 mutations (also index 8) **hang** (game freezes at GO)

### v13 Mutation Details

**File**: `SS01_n.seq_` (Walkie Talkie Man, Normal)  
**Target**: First opcode `0x02` at file offset `0x24E`  
**Payload**: 14 bytes starting at `0x250`  
**Mutation**: Payload index 8 (file offset `0x258`)

**Variants tested**:
- v13a: `0x01 → 0x00` (decrement by 1)
- v13b: `0x01 → 0x02` (increment by 1)
- v13c: `0x01 → 0x03` (increment by 2)
- v13d: `0x01 → 0xFF` (set to max)
- v13e: `0x01 → 0x80` (set to 128)

**All variants**: Hang at "GO" screen.

### Why This Is Puzzling

1. **Same byte, different results**: Earlier mutations of index 8 worked, v13 mutations hang
2. **Minimal change**: Only 1 byte changed, yet game completely freezes
3. **Timing**: Hang occurs at "GO" - after file load, during initialization/validation phase
4. **No visual feedback**: Can't see what's wrong because it hangs before rendering

---

## 📊 Current SEQ Format Understanding (75%)

### What We Know ✅

#### Header Structure (90% understood)
- **Size**: 128 bytes
- **Key fields**:
  - `0x00-0x03`: Data size indicator (uint32, ~400× file size)
  - `0x04-0x07`: Format version (3077 - constant)
  - `0x50-0x53`: Pre-roll time (5000ms for Normal difficulty)
- **BPM**: Embedded in file (108 BPM for Walkie Talkie Man)

#### Timing Format (80% understood)
- **Encoding**: Delta-encoded uint8 values
- **Base time**: Pre-roll from header (5000ms)
- **Calculation**: `time = previous_time + delta`
- **Successfully decoding**: 708 notes spanning 67 seconds
- **Validation**: Times increase monotonically

#### Opcode Structure (70% understood)
- **Format**: `[opcode:1 byte][length:1 byte][data:variable length]`
- **Common opcodes**:
  - `0x00`: Most common (21-46 occurrences)
  - `0x01`: Rare (6 occurrences)
  - `0x02`: Very rare (2-3 occurrences) ← **This is what we're mutating**
  - `0x10`: Rare (1-3 occurrences)
  - `0x40`: Rare (1-3 occurrences)

#### First Opcode (0x02) Structure
**Location**: File offset `0x24E`  
**Structure**:
```
0x24E: 0x02 (opcode)
0x24F: 0x0E (length = 14 bytes)
0x250-0x25D: Payload (14 bytes)
```

**Payload bytes** (hex):
```
02 28 01 93 01 ff 04 30 9b 02 02 ad d2 10
```

**Index mapping** (payload offset → file offset):
- Index 0 → `0x250`: `0x02`
- Index 1 → `0x251`: `0x28`
- Index 2 → `0x252`: `0x01`
- ...
- Index 8 → `0x258`: `0x30` ← **This is what we're mutating**
- ...

### What We Don't Know ⚠️

1. **Opcode meanings**: What does opcode `0x02` do?
2. **Payload structure**: What do the 14 bytes represent?
3. **Index 8 meaning**: What is byte at payload index 8?
4. **Validation logic**: What checks does the game perform that cause hangs?
5. **Record structure**: Is this a 14-byte record? What are the fields?

---

## 🔍 Assembly Analysis Results

### Analysis Tool Results

**File analyzed**: `decompiled/arm9/asm/main_5.s` (4.7 MB, 4,477 functions)

**Patterns found**:
- **2,812 byte read operations** (`ldrb`/`ldrh` patterns)
- **6,508 validation checks** (`cmp` + conditional branch)
- **16 potential opcode dispatch patterns** (switch/case-like structures)
- **1,080 loop patterns** (increment/decrement loops)

### Key Findings

#### 1. Opcode Dispatch Pattern (Line 36507)
```assembly
func_0201ff3c: ; 0x0201ff3c
    ldrb r2, [r1], #0x1      ; Load byte (opcode?)
    strb r2, [r0, #0x0]
    ldrb r2, [r0, #0x0]
    cmp r2, #0x6              ; Compare to 6
    addls pc, pc, r2, lsl #0x2  ; Jump table (switch/case)
    b .L_0201ffac
.L_0201ff54: ; jump table
    b .L_0201ffac ; case 0
    b .L_0201ffb4 ; case 1
    b .L_0201ffb4 ; case 2
    ...
```

**Observation**: This looks like an opcode dispatcher with a jump table for opcodes 0-6.

#### 2. Sequential Byte Reading Loop (Line 12259)
```assembly
.L_0200bd30:
    cmp r7, #0x0
    ble .L_0200bd88
    ldrb r4, [r0], #0x1      ; Read byte sequentially
    ands r2, r4, #0x7f        ; Mask lower 7 bits
    tst r4, #0x80            ; Test bit 7
    bne .L_0200bd68
    add r2, r2, #0x1
    sub r7, r7, r2
```

**Observation**: This looks like a variable-length encoding reader (similar to delta-encoded times).

#### 3. Validation Check Pattern (Common)
```assembly
    cmp r0, #0x0
    beq .L_020030ec          ; Branch if zero
    ldr r0, [r0, #0x230]
    cmp r0, #0x0
    beq .L_020030ec
```

**Observation**: Many validation checks that could cause hangs if data is invalid.

### What We Need

**Goal**: Find the SEQ file loading and parsing code.

**Challenges**:
1. **No string literals**: Assembly doesn't contain "seq" or "SS01_n" strings
2. **Large codebase**: 4,477 functions to search
3. **No symbols**: Raw assembly, no function names
4. **Indirect references**: File paths might be loaded from data tables

**Approach needed**:
- Search for file loading patterns (NitroFS access)
- Find opcode parsing loops
- Identify validation checks that could cause "GO" hangs
- Map opcode `0x02` to its handler function

---

## 🎯 What We Need From ChatGPT

### Primary Questions

1. **Why does index 8 mutation cause "GO" hang?**
   - What validation might the game perform at "GO" screen?
   - What could index 8 represent that would cause initialization to fail?
   - Why did earlier mutations work but v13 mutations hang?

2. **What is the 14-byte payload structure?**
   - Is this a record? What are the fields?
   - What does index 8 represent?
   - What are the safe ranges for each field?

3. **How to find SEQ parsing code in assembly?**
   - What patterns should we search for?
   - How do DS games typically load files from NitroFS?
   - What assembly patterns indicate opcode dispatch?

4. **What validation checks cause hangs?**
   - What checks might occur at "GO" screen?
   - What data structures are validated?
   - What invariants must be maintained?

### Secondary Questions

5. **Why the contradiction?**
   - Why did v2/v10 mutations work but v13 mutations hang?
   - Could there be multiple code paths?
   - Could timing matter (earlier vs later in file)?

6. **How to safely mutate?**
   - What fields are safe to mutate?
   - What fields cause hangs?
   - How to identify safe ranges?

7. **Next steps?**
   - Should we focus on assembly analysis?
   - Should we try different mutations?
   - Should we use GDB debugging (if we can get it working)?

---

## 📋 Test History Summary

### Working Mutations ✅
- **v2**: Changed coordinate Y from `0x000F` to `0x0064` → **Worked** (game loaded, notes appeared)
- **v10**: Various index 8 mutations → **Worked** (game loaded, visual changes observed)

### Hanging Mutations ❌
- **v3**: Aggressive XOR mutations → **Hang at GO**
- **v11**: XOR mutations in opcode payloads → **Hang at GO**
- **v12**: Swapped record0 with record1 bytes → **Hang at GO**
- **v13**: Index 8 mutations → **Hang at GO** ← **Current issue**

### Pattern Observed
- **Coordinate changes**: Often work
- **Opcode payload mutations**: Often hang
- **Index 8 mutations**: Mixed results (worked before, hangs now)

---

## 🔧 Tools & Files Available

### Analysis Tools
- `complete_seq_decoder.py`: Decodes SEQ files to JSON
- `analyze_asm_for_seq_patterns.py`: Searches assembly for patterns
- `mutate_seq_byte.py`: Mutates single bytes in SEQ files
- `compare_difficulties.py`: Compares SEQ files across difficulties

### Decompiled Code
- `decompiled/arm9/asm/main_5.s`: Main ARM9 assembly (4.7 MB)
- `decompiled/arm9/asm/itcm_0.s`: ITCM assembly
- `decompiled/arm9/asm/dtcm_1.s`: DTCM assembly

### Test ROMs
- `rom_hacking/patched_roms/Elite Beat Agents (SEQ Test Mod v13a).nds`
- `rom_hacking/patched_roms/Elite Beat Agents (SEQ Test Mod v13b).nds`
- `rom_hacking/patched_roms/Elite Beat Agents (SEQ Test Mod v13c).nds`
- `rom_hacking/patched_roms/Elite Beat Agents (SEQ Test Mod v13d).nds`
- `rom_hacking/patched_roms/Elite Beat Agents (SEQ Test Mod v13e).nds`

### Reference Files
- `rom_extract/eba/files/data/seq/SS01_n.seq_`: Original SEQ file
- `rom_extract/eba/files/data/seq/SS01_e.seq_`: Easy difficulty (for comparison)
- `rom_extract/eba/files/data/seq/SS01_h.seq_`: Hard difficulty (for comparison)

---

## 🎯 Hypotheses to Test

### Hypothesis 1: Index 8 is a Validation Field
**Theory**: Index 8 is checked during "GO" initialization. Invalid values cause hang.

**Test**: Try values that appear in other opcodes of the same type.

### Hypothesis 2: Index 8 is an Array Index
**Theory**: Index 8 is used to index into an array. Out-of-range values cause hang.

**Test**: Try values 0-15 (common array sizes).

### Hypothesis 3: Index 8 is Part of a Multi-Byte Field
**Theory**: Index 8 is the low byte of a 16-bit field. Only certain combinations are valid.

**Test**: Try mutations that preserve the high byte relationship.

### Hypothesis 4: Context-Dependent Validation
**Theory**: The game validates index 8 in context with other fields. Earlier mutations worked because other fields were different.

**Test**: Compare v2/v10 mutations with v13 mutations byte-by-byte.

### Hypothesis 5: Timing-Dependent Validation
**Theory**: The game performs different validation at different times. "GO" screen triggers stricter validation.

**Test**: Try mutations that don't trigger "GO" validation.

---

## 📝 Next Steps (Pending ChatGPT Guidance)

### Option A: Assembly Analysis
- Search for SEQ file loading code
- Find opcode `0x02` handler
- Identify validation checks
- Map to assembly addresses

### Option B: Targeted Mutations
- Try values from other opcodes
- Try values 0-15 (array indices)
- Try preserving multi-byte relationships
- Document safe ranges

### Option C: GDB Debugging
- Get GDB working with melonDS
- Capture hang location
- Inspect registers at hang
- Trace execution to find validation

### Option D: Comparative Analysis
- Compare v2/v10 (working) with v13 (hanging)
- Find byte differences
- Identify what changed
- Test hypothesis

---

## 🚀 Expected Outcomes

### Short-term
- Understand why v13 hangs
- Identify safe mutation ranges
- Find SEQ parsing code location

### Medium-term
- Map full 14-byte record structure
- Understand opcode meanings
- Create safe mutation guidelines

### Long-term
- Complete SEQ format specification
- Build encoder (JSON → SEQ)
- Enable custom chart creation

---

## 📊 Current Status

**SEQ Format Understanding**: 75%  
**Hang Issue**: Critical (blocking progress)  
**Assembly Analysis**: Initial patterns found, need guidance  
**Next Action**: Awaiting ChatGPT recommendations

---

**Request**: Please provide theoretical guidance on:
1. Why index 8 mutations cause "GO" hangs
2. How to find SEQ parsing code in assembly
3. What validation checks might occur at "GO" screen
4. Recommended next steps (assembly analysis, mutations, or debugging)

**Files available**: All analysis tools, decompiled assembly, test ROMs, and reference files are available for ChatGPT to reference if needed.

