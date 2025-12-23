# ChatGPT Upload Guide: What to Include

**Date**: 2025-01-20  
**Purpose**: Curated package for ChatGPT to help with SEQ format analysis

---

## ✅ **RECOMMENDED: ROM Hacking Only (Option A)**

**Include these folders:**

### 1. `rom_hacking/` (Essential - Current Focus)
- ✅ `tools/` - All Python scripts (32 files)
- ✅ `docs/` - All analysis documents (61 files)
- ✅ `charts/` - Modified SEQ files (29 files)
- ✅ `patches/` - Any relevant patches
- ✅ `emulators/` - Config files (melonDS.toml, GDB scripts)
- ❌ `tmp_extract/` - Exclude (large extracted assets, can regenerate)
- ❌ `patched_roms/` - Exclude (large ROM files)

### 2. `decompiled/` (Essential - ASM Analysis)
- ✅ `arm9/asm/` - All assembly files
- ✅ Any other decompiled code

### 3. Root Level Files (If Relevant)
- ✅ `SS01_n_decoded.json` - Decoded SEQ example
- ✅ Any root-level analysis docs

---

## ❌ **EXCLUDE: EBA Music Lives Project**

**The `src/`, `build/`, `assets/` folders are a separate C++ remake project** and are NOT related to ROM hacking/SEQ format research:

- ❌ `src/` - C++ source code for remake
- ❌ `build/` - Build outputs
- ❌ `assets/` - Game assets for remake
- ❌ `analysis_out/` - Video analysis (unrelated)
- ❌ `rom_extract/` - Large extracted ROM assets (can regenerate)
- ❌ `reference/` - Reference videos/music (large files)

**Why exclude?**
- EBA Music Lives is a separate Unity/C++ remake project
- Not related to reverse engineering the original DS ROM format
- Would add noise and bloat the package
- ChatGPT needs assembly analysis, not C++ code

---

## 📦 **Recommended ZIP Structure**

### Option 1: Single Curated ZIP (Recommended)
```
eba_seq_research.zip
├── rom_hacking/
│   ├── tools/          (all Python scripts)
│   ├── docs/           (all markdown docs)
│   ├── charts/         (SEQ files)
│   ├── patches/        (if any)
│   └── emulators/      (config files)
├── decompiled/
│   └── arm9/asm/       (assembly files)
└── SS01_n_decoded.json (example decoded file)
```

**Estimated size**: ~5-10 MB (much smaller than full project)

### Option 2: Two ZIPs (If Single is Too Large)
1. **Code & Analysis ZIP**: `tools/`, `docs/`, `decompiled/`
2. **Data ZIP**: `charts/` (SEQ files only)

---

## 🎯 **What ChatGPT Needs**

**Primary Goals** (from your message):
1. Identify exactly where record0[2] / payload[8] is read and used
2. Reconstruct the per-entry parse layout in `func_02069ffc`
3. Confirm valid value ranges and failure behavior

**Current Understanding**:
- Stream-based parsing, object construction, linking via loop counter
- record0[2] is NOT r8 (r8 is loop counter)
- Field_5 (payload[8]) is read at offset 8, stored to `[sp+0x28]`, clamped in `func_0206aa3c`

**What You Want Next**:
- A concrete, human-readable spec of the relevant SEQ fields
- Validation rules for payload[8] values
- Complete parse layout documentation

---

## 📋 **Quick Checklist Before Upload**

- [ ] Include `rom_hacking/tools/` (all Python scripts)
- [ ] Include `rom_hacking/docs/` (all analysis docs)
- [ ] Include `rom_hacking/charts/` (SEQ files)
- [ ] Include `decompiled/arm9/asm/` (assembly files)
- [ ] Include `rom_hacking/emulators/` (GDB scripts, configs)
- [ ] Exclude `rom_hacking/tmp_extract/` (large, regenerable)
- [ ] Exclude `rom_hacking/patched_roms/` (large ROM files)
- [ ] Exclude `src/`, `build/`, `assets/` (EBA Music Lives project)
- [ ] Exclude `analysis_out/` (video analysis)
- [ ] Exclude `rom_extract/` (large extracted assets)

---

## 💡 **Why This Structure?**

**ChatGPT can:**
- ✅ Read Python tools and correlate with ASM
- ✅ Trace assembly logic
- ✅ Cross-reference scripts with code
- ✅ Build parse timeline
- ✅ Help write spec/encoder logic

**ChatGPT cannot:**
- ❌ Execute binaries or emulate the game
- ❌ Need large asset files
- ❌ Need C++ remake code

**Focus = ROM hacking research, not the remake project**

---

## 🚀 **Ready to Upload?**

Once you've created the ZIP, upload it and send this message:

> **Primary goals:**
> 1. Identify exactly where record0[2] / payload[8] is read and used
> 2. Reconstruct the per-entry parse layout in `func_02069ffc`
> 3. Confirm valid value ranges and failure behavior
>
> **Current understanding:**
> Stream-based parsing, object construction, linking via loop counter; record0[2] is field_5 at parse offset 8, stored to [sp+0x28], clamped in func_0206aa3c to [object+0x60]. Need to find where [object+0x60] is used as table index.
>
> **What I want next:**
> A concrete, human-readable spec of the relevant SEQ fields and validation rules.




