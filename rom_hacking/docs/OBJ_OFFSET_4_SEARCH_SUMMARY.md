# [obj+0x4] Search Summary

**Date**: 2025-01-24  
**Status**: Partial Progress - Found modifications but not initial assignment  
**Goal**: Find where `[obj+0x4]` is initially set to point to data buffer

---

## ✅ What We've Found

### Functions That READ `[obj+0x4]`

1. **`func_020676d8`** (object initialization):
   - Line 125009: `ldr r2, [r4, #0x4]` - reads and modifies bits
   - **Doesn't set initial value**

2. **`func_02068140`** (called by `func_0206aa3c`):
   - Line 125775: `ldr ip, [r0, #0x4]` - reads existing value
   - Line 125784: `str r1, [r0, #0x4]` - **MODIFIES bits in existing value**
   - **Not the initial setter - modifies what's already there**

3. **`func_0206ac74`** (called by `func_0206aa3c`):
   - Line 128997: `ldreq r0, [r10, #0x4]` - reads value
   - Line 129000: `ldr r0, [r10, #0x4]` - reads value again
   - **Uses existing value, doesn't set it**

4. **`func_020268c8`** (caller of `func_02027eb8`):
   - Line 44486: `ldr r0, [r4, #0x4]` - checks if NULL
   - **If NULL, returns early - so `[obj+0x4]` must be set before this**

### Functions That WRITE `[obj+0x4]`

1. **`func_02068140`**:
   - Line 125784: `str r1, [r0, #0x4]` - **MODIFIES bits, doesn't set pointer**
   - Modifies the value that's already there (bit manipulation)

---

## ❌ What We Haven't Found

### Missing: Initial Pointer Assignment

**We haven't found where `[obj+0x4]` is initially set to point to a data buffer!**

**Possible locations**:
1. ❓ Set to point to `[obj+0x40]` buffer after it's filled (not found)
2. ❓ Set from a parameter during object construction (need to check all callers)
3. ❓ Set conditionally when object is used (need to check before `func_020268c8` / `func_02026c50`)
4. ❓ Set in a function we haven't examined yet

---

## 🎯 Key Insight

**`func_02027eb8` reads data from `[[obj+0x4]]`**:
- Byte 0 → `[obj+0x6A]` (flag for -0x10 bias)
- Byte 1 → `[obj+0x68]` (bitmask)
- Byte 2+ → `[obj+0x60]` (variable-length encoded payload[8])

**This data structure must exist somewhere!** It's likely:
- The buffer at `[obj+0x40]` (filled from stream)
- A separate buffer allocated elsewhere
- Part of another object

---

## 🔍 Next Investigation Steps

1. **Check if `[obj+0x4]` is set to `[obj+0x40]`**:
   - Search for pattern: `ldr rX, [rY, #0x40]` followed by `str rX, [rY, #0x4]`
   - Check functions called after `func_0206aa3c` completes

2. **Check object initialization**:
   - `func_0206a948` - does it set `[obj+0x4]` to NULL or initial value?
   - Check if `func_020290c0` (malloc) initializes allocated memory

3. **Check callers of objects**:
   - Who calls `func_020268c8` / `func_02026c50`?
   - Do they set `[obj+0x4]` before calling?

4. **GDB dynamic analysis**:
   - Set breakpoint at `func_02027eb8` entry
   - Inspect `[obj+0x4]` value
   - Dump memory at `[[obj+0x4]]` to see what it points to

---

## 📊 Current Status

**Progress**: ~40% complete
- ✅ Found where `[obj+0x4]` is modified (`func_02068140`)
- ✅ Found where `[obj+0x4]` is read/used
- ❌ **Missing: Initial assignment of pointer value**

**Next Action**: Check if `[obj+0x4]` is set to point to `[obj+0x40]` buffer, or search for other assignment patterns.

---

**Status**: Need to find initial assignment - likely points to `[obj+0x40]` buffer or is set from a parameter



