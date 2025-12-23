# Next Steps After Field Assignment Analysis

**Date**: 2025-01-24  
**Status**: Ready for next phase  
**Context**: We've identified how `[obj+0x60]` (payload[8]) is used, but need to trace the complete data flow from SEQ file to crash

---

## 🎯 Current Understanding (What We Know)

### ✅ PROVEN

1. **Crash Mechanism** (`func_02027e5c`):
   - `[obj+0x60]` is used as a **byte offset** into a buffer at `[obj+0x18]`
   - When `[obj+0x6A] != 0`, it subtracts `0x10` before reading
   - If `[obj+0x60] = 0` and `[obj+0x6A] != 0`, the pointer becomes `base - 0x14`, causing Data Abort

2. **Field Assignment** (`func_02027eb8`):
   - `[obj+0x6A]` ← bit 0x20 of `[[obj+0x4], #0x0]` (controls -0x10 bias)
   - `[obj+0x68]` ← `[[obj+0x4], #0x1]` shifted left by 4, OR'd with 0x4000 (bitmask)
   - `[obj+0x60]` ← variable-length encoded value from `[[obj+0x4], #0x2]` onwards (payload[8])
   - `[obj+0x18]` ← conditionally from `[obj+0x38]`, `[obj+0x48]`, or `[obj+0x14]` (buffer base)

3. **Parse Layout** (`func_02069ffc`):
   - Byte 8 of parsed entry = `payload[8]/record0[2]` = file offset 0x258
   - Stored to `[sp+0x28]` → passed to `func_0206aa3c` → clamped to `[obj+0x60]`

### ⚠️ MISSING PIECES

1. **`[obj+0x4]` source**: Where does this pointer come from? It's the key to mapping SEQ data to object fields
2. **`[obj+0x48]` source**: Buffer size/limit - where is it set for case 1 objects?
3. **SEQ → `[obj+0x4]` mapping**: How does parsed SEQ data become the pointer at `[obj+0x4]`?

---

## 🎯 Recommended Next Step: Trace `[obj+0x4]` Assignment

### Why This Is Critical

`func_02027eb8` reads ALL its field data from `[[obj+0x4]]`:
- Line 46105: `ldr r1, [r1, #0x4]` - loads pointer from `[obj+0x4]`
- Line 46107: `ldrb r0, [r1, #0x0]` - reads byte 0 (becomes `[obj+0x6A]`)
- Line 46120: `ldrb r2, [r1, #0x1]` - reads byte 1 (becomes `[obj+0x68]`)
- Line 46122: `add r0, r1, #0x2` - pointer to byte 2+ (becomes `[obj+0x60]`)

**If we find where `[obj+0x4]` is set, we can trace it back to SEQ data!**

### How to Find It

**Step 1: Search for writes to `[obj+0x4]` in object construction**

```bash
# Search for str instructions writing to offset 0x4
grep -n "str.*\[r[0-9]*, #0x4\]" decompiled/arm9/asm/main_5.s | head -20
```

**Step 2: Check object constructors**

Functions to check:
- `func_0206a948` (case 1 object constructor) - already checked, doesn't set it
- `func_0206e0dc` (case 2 object constructor)
- `func_020676d8` (called by `func_0206a948`)
- `func_02068140` (called by `func_0206aa3c`)

**Step 3: Trace back from `func_02069ffc`**

The object returned by `func_02069ffc` must have `[obj+0x4]` set somewhere. Check:
- What does `func_02069ffc` return? (object pointer in `r4`)
- Where is this object allocated?
- What fields are set before returning?

**Step 4: Check if `[obj+0x4]` points to SEQ buffer data**

If `[obj+0x4]` points directly into the SEQ buffer (or a copy), then:
- `[[obj+0x4], #0x0]` = SEQ byte at some offset
- `[[obj+0x4], #0x1]` = SEQ byte at offset+1
- `[[obj+0x4], #0x2]` = SEQ byte at offset+2 (variable-length encoded `[obj+0x60]`)

This would complete the SEQ → object field mapping!

---

## 🔍 Alternative Approach: Find Where `[obj+0x48]` is Set

### Why This Matters

`[obj+0x48]` is the buffer size/limit used to clamp `[obj+0x60]` in `func_0206aa3c`:
- Line 128816: `ldr r2, [r5, #0x48]` - loads limit
- Line 128846-128848: `cmp r0, r2` / `movhs r0, r2` / `strh r0, [r5, #0x60]` - clamps value

**If we find where `[obj+0x48]` is set, we can understand the buffer size constraint.**

### How to Find It

**Step 1: Search for writes to `[obj+0x48]` in case 1 path**

```bash
# Search for str instructions writing to offset 0x48
grep -n "str.*\[r[0-9]*, #0x48\]" decompiled/arm9/asm/main_5.s | grep -A 10 -B 10 "func_0206"
```

**Step 2: Check initialization functions**

- `func_020676d8` (called by `func_0206a948`)
- `func_02068140` (called by `func_0206aa3c`)
- Any function that sets up the object before `func_02027eb8` is called

**Step 3: Check if it comes from SEQ data**

If `[obj+0x48]` is set from SEQ data, it might be:
- A constant per-song
- A value from the SEQ header
- A value from a different SEQ record type

---

## 📋 Complete Data Flow (What We're Building Toward)

```
SEQ File (offset 0x258 = payload[8])
  ↓
func_02069ffc (parse entry)
  ↓
[sp+0x28] = field_5 (payload[8])
  ↓
func_0206aa3c (object construction)
  ↓
[obj+0x60] = min(field_5, [obj+0x48])  ← CLAMPED
  ↓
func_02027eb8 (field assignment)
  ↓
[obj+0x6A] = bit 0x20 of [[obj+0x4], #0x0]
[obj+0x68] = [[obj+0x4], #0x1] << 4 | 0x4000
[obj+0x60] = variable-length decode from [[obj+0x4], #0x2]
[obj+0x18] = buffer base (from [obj+0x38], [obj+0x48], or [obj+0x14])
  ↓
func_02027e5c (uses [obj+0x60] as byte offset)
  ↓
ptr = [obj+0x18] + [obj+0x60] - (0x10 if [obj+0x6A] != 0)
  ↓
If ptr < buffer base → Data Abort → Crash
```

**Missing links**:
- ❓ Where does `[obj+0x4]` come from? (SEQ data pointer?)
- ❓ Where does `[obj+0x48]` come from? (buffer size?)
- ❓ Where does `[obj+0x18]` base buffer come from? (allocated buffer?)

---

## 🎯 Immediate Action Plan

### Option A: Trace `[obj+0x4]` (Recommended - Highest Impact)

1. Search for `str.*\[r[0-9]*, #0x4\]` in object construction functions
2. Check `func_020676d8` and `func_02068140` for field initialization
3. Trace back from `func_02069ffc` return value
4. Determine if `[obj+0x4]` points to SEQ buffer or allocated data

**Expected outcome**: Complete SEQ → object field mapping

### Option B: Trace `[obj+0x48]` (Alternative)

1. Search for `str.*\[r[0-9]*, #0x48\]` in case 1 object path
2. Check initialization functions called before `func_02027eb8`
3. Determine if it's a constant, SEQ-derived, or computed value

**Expected outcome**: Understand buffer size constraints

### Option C: GDB Dynamic Analysis (If Static Analysis Stalls)

1. Set breakpoint at `func_02027eb8` entry
2. Inspect `[obj+0x4]` value
3. Dump memory at `[[obj+0x4]]` to see what data it points to
4. Correlate with SEQ file bytes

**Expected outcome**: Direct observation of runtime values

---

## 📊 Success Criteria

You'll know you've succeeded when you can answer:

1. ✅ **Where does `[obj+0x4]` point to?** (SEQ buffer? Allocated data? Another object?)
2. ✅ **What SEQ bytes correspond to `[[obj+0x4], #0x0]`, `[[obj+0x4], #0x1]`, `[[obj+0x4], #0x2]`?**
3. ✅ **Where is `[obj+0x48]` set and what determines its value?**
4. ✅ **What is the complete SEQ → object field mapping?**

Once you have these answers, you'll be able to:
- Write a complete SEQ format specification
- Generate safe custom charts
- Understand why value 0 crashes in some contexts but not others
- Implement proper validation in your encoder

---

## 🚀 Recommended Starting Point

**Start with Option A: Trace `[obj+0x4]`**

This is the highest-impact investigation because:
- It directly connects SEQ data to object fields
- It's the missing link in the data flow
- Once found, it will reveal the complete mapping

**Command to start**:
```bash
grep -n "str.*\[r[0-9]*, #0x4\]" decompiled/arm9/asm/main_5.s | grep -A 15 -B 5 "func_0206"
```

This will show you all writes to offset 0x4 in functions starting with `func_0206`, which are likely in the object construction path.

---

**Status**: Ready to trace `[obj+0x4]` assignment ← **START HERE**



