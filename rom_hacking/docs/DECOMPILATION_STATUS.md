# Decompilation Status & Timeline

**Date**: 2025-01-20  
**Goal**: Extract ROM + decode assets/scripts for ROM hacking (NOT full code decompilation)

---

## ✅ Completed (Minutes-Hours Range)

### Phase 1: ROM Extraction ✅ DONE (~10 minutes)
- **ROM extracted**: 21,098 files to `rom_extract/eba/`
- **NitroFS unpacked**: All files accessible
- **File inventory**: Complete file list with sizes
- **Chart files located**: `data/seq/*.seq_` (172 files)
- **Audio files located**: `data/bgm/` and `data/sdat/`
- **Asset files**: Graphics, models, animations all extracted

**Status**: ✅ Complete - We have all the files we need

---

## 🔄 In Progress (Hours Range)

### Phase 2: Asset/Script Decoding ✅ IN PROGRESS
**Goal**: Understand formats enough to edit/repack

**Completed**:
- ✅ Chart files identified (`.seq_` format)
- ✅ File structure analyzed (headers, data sections)
- ✅ Comparison tool created (SS01 vs SS02)
- ✅ Initial hex analysis done

**In Progress**:
- 🔄 SEQ format decoding (chart structure)
- 🔄 Audio format identification
- ⏳ Script format (if any)

**Next Steps**:
- HxD manual analysis
- Format specification document
- Python repacker tools

**Estimated Time**: 30-90 minutes for "actionable info" ✅ We're here!
**Same-day iteration**: Decode enough for Cursor to write editing tools

---

## ⏳ Optional: Full Code Decompilation (Days-Weeks)

### Phase 3: ARM9 Code Analysis (Optional)
**Status**: ✅ Done (but not needed for asset hacking)

- ARM9 disassembled: `decompiled/arm9/asm/main_5.s`
- Symbols extracted: `decompiled/arm9/symbols.txt`
- **Note**: This is the "days-weeks" full decompilation, but we don't need it for asset hacking!

**Why we did it**: To search for chart loading code (optional)
**Why we don't need it**: We can reverse-engineer formats from the files themselves

---

## 📊 Current Status vs ChatGPT's Estimate

### ChatGPT's Timeline for "Extract + Decode Assets":
- **ROM extraction**: 1-10 minutes ✅ DONE (10 min)
- **Asset decoding**: 30-90 minutes for "actionable info" ✅ IN PROGRESS
- **Same-day iteration**: Decode enough for editing tools ⏳ NEXT

### Where We Are:
✅ **Extraction**: Complete  
🔄 **Decoding**: In progress (HxD analysis phase)  
⏳ **Tools**: Ready to build once format is understood

---

## 🎯 Fastest Path Forward (Per ChatGPT)

1. ✅ **Extract** → DONE
2. ✅ **Build inventory** → DONE (file list + sizes)
3. 🔄 **Identify formats** → IN PROGRESS (SEQ analysis)
4. ⏳ **Write Python repacker(s)** → NEXT
5. ⏳ **Test in emulator** → AFTER repacker

---

## 💡 Key Insight

**We're doing the RIGHT approach**:
- ✅ Extraction done (minutes)
- ✅ Asset identification in progress (hours)
- ✅ Will build tools based on format understanding
- ❌ NOT doing full code decompilation (days-weeks) - we don't need it!

**The "decompilation" we did** (ARM9 disassembly) was just to search for clues, but we can reverse-engineer formats from the files themselves, which is faster.

---

## 🚀 Next Steps

1. **HxD analysis** (30-60 min) - Manual format investigation
2. **Format spec** (30 min) - Document what we find
3. **Python tools** (1-2 hours) - Build repacker based on spec
4. **Test** (30 min) - Try patching ROM and test in emulator

**Total remaining**: ~2-4 hours to get working repacker tools

---

**Status**: On track! We're in the "hours" phase, not "days-weeks" phase. 🎯

