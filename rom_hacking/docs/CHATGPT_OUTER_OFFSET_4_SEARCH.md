# ChatGPT: Finding [Outer+0x4] Assignment

**Date**: 2025-01-24  
**Critical Insight**: We've been confusing Outer and Sub object bases!  
**Goal**: Find where `[Outer+0x4]` is initially set (the pointer that `func_02027eb8` loads)

---

## 🎯 The Problem (Corrected)

### Two Object Bases

1. **Outer Object** (`Outer`): The 0x7c-byte object returned by `func_02069ffc`
2. **Sub Object** (`Sub`): Sub-struct at `Outer + 0x18` that `func_02027eb8` operates on

### The Critical Line

**`func_02027eb8`** (line 46105):
```assembly
ldr r1, [r1, #0x4]    ; r1 = [Outer + 0x4] ← LOADS POINTER FROM OUTER!
```

This loads a pointer from `[Outer+0x4]`, then reads data from that pointer to set Sub object fields.

**We need to find where `[Outer+0x4]` is initially set to point to a data buffer!**

---

## ✅ What We Know

### Object Creation Path

```
func_02069ffc (parse entry)
  → func_0206a948 (allocate 0x7c bytes via func_020290c0)
    → func_020676d8 (initialize Outer fields)
      → Line 125009: ldr r2, [r4, #0x4] ← READS [Outer+0x4]!
      → Line 125015: str r1, [r4, #0x4] ← MODIFIES bits, doesn't set pointer
  → func_0206aa3c (process Outer)
    → func_02068140 (modify Outer fields)
      → Line 125775: ldr ip, [r0, #0x4] ← READS [Outer+0x4]!
      → Line 125784: str r1, [r0, #0x4] ← MODIFIES bits, doesn't set pointer
      → Lines 125787-125791: Sets [Outer+0x18], [Outer+0x1C], [Outer+0x20] from [r3]
```

### Key Finding: `func_020676d8` Reads Before Modifying

**`func_020676d8`** (line 125009):
```assembly
ldr r2, [r4, #0x4]    ; r2 = [Outer + 0x4] ← READS existing value!
; ... bit manipulation ...
str r1, [r4, #0x4]    ; [Outer + 0x4] = modified bits
```

**This means `[Outer+0x4]` must be set BEFORE `func_020676d8` is called!**

### Key Finding: `func_02068140` Sets Other Fields from `[r3]`

**`func_02068140`** (lines 125785-125791):
```assembly
ldr r2, [r3, #0x0]
str r2, [r0, #0x18]    ; [Outer + 0x18] = [r3+0x0]
ldr r2, [r3, #0x4]
str r2, [r0, #0x1c]    ; [Outer + 0x1C] = [r3+0x4]
ldr r2, [r3, #0x8]
str r2, [r0, #0x20]    ; [Outer + 0x20] = [r3+0x8]
```

**Question**: Does `[r3]` also contain the pointer that should go into `[Outer+0x4]`?

---

## 🔍 Full Function Bodies Needed

### 1. `func_0206aa3c` (Full Body)

**Call to `func_02068140`** (line 128807):
```assembly
bl func_02068140    ; func_02068140(r0=Outer, r1=?, r2=?, r3=?)
```

**Call site in `func_02069ffc`** (lines 128139-128148):
```assembly
ldr r1, [sp, #0x24]        ; r1 = field_3 (u32 value)
add r3, sp, #0x28          ; r3 = pointer to sp+0x28 (where field_5/payload[8] is stored!)
str r1, [sp, #0x0]
ldrb r1, [sp, #0xc]        ; r1 = field_7
str r1, [sp, #0x4]
ldrh r1, [sp, #0x16]       ; r1 = field_8 (u16)
str r1, [sp, #0x8]
ldrsb r1, [sp, #0x11]      ; r1 = field_1
ldrsb r2, [sp, #0x10]      ; r2 = field_2
bl func_0206aa3c           ; func_0206aa3c(r0=Outer, r1=field_1, r2=field_2, r3=sp+0x28, stack params)
```

**Inside `func_0206aa3c`** (lines 128800-128807):
```assembly
func_0206aa3c: ; 0x0206aa3c
    stmdb sp!, {r3, r4, r5, r6, r7, lr}
    sub sp, sp, #0x8
    ldr r4, [sp, #0x20]            ; r4 = from stack (field_3)
    mov r5, r0                     ; r5 = Outer
    str r4, [sp, #0x0]
    bl func_02068140               ; func_02068140(r0=Outer, r1=field_1, r2=field_2, r3=sp+0x28)
```

**Key Finding**: `r3 = sp + 0x28` points to where `field_5` (payload[8]) is stored on the stack!

**But `func_02068140` uses `[r3]` to set `[Outer+0x18]`, `[Outer+0x1C]`, `[Outer+0x20]`** - so `[r3]` must contain 3 pointers/values, not just payload[8]!

**Question**: What's actually at `sp+0x28`? Is it a pointer to a data structure?

### 2. `func_020676d8` (Full Body with Outer Base)

```125003:125039:decompiled/arm9/asm/main_5.s
func_020676d8: ; 0x020676d8
    stmdb sp!, {r4, lr}
    ldr r2, .L_02067758
    mov r4, r0                      ; r4 = Outer
    str r2, [r4, #0x0]             ; [Outer + 0x0] = vtable pointer
    ldr r2, [r4, #0x4]             ; r2 = [Outer + 0x4] ← READS!
    and r0, r1, #0xff
    bic r1, r2, #0xff
    orr r1, r1, r0
    bic r0, r1, #0xff00
    bic r1, r0, #0xff0000
    str r1, [r4, #0x4]             ; [Outer + 0x4] = modified bits
    ; ... initializes other fields to 0 ...
```

**Key**: Reads `[Outer+0x4]` before modifying - **must be set earlier!**

### 3. `func_020290c0` (Malloc Implementation)

```47578:47584:decompiled/arm9/asm/main_5.s
func_020290c0: ; 0x020290c0
    ldr ip, .L_020290cc
    mov r1, #0x4
    bx ip
.L_020290cc: .word func_020281d0
```

**Calls `func_020281d0`** - need to check if it zeroes memory!

---

## 🎯 Questions for ChatGPT

### Primary Question

**Where is `[Outer+0x4]` initially set to point to a data buffer?**

**Constraints**:
- Must be set BEFORE `func_020676d8` reads it (line 125009)
- Must be a valid pointer (not NULL) when `func_020268c8` checks it (line 44486)
- Points to data that `func_02027eb8` reads (variable-length encoded)

### Specific Questions

1. **Does `func_020290c0` / `func_020281d0` zero memory?**
   - If yes, `[Outer+0x4]` starts as 0
   - If no, it starts as uninitialized junk

2. **What is `r3` when `func_02068140` is called in `func_0206aa3c`?**
   - `func_02068140` sets `[Outer+0x18]`, `[Outer+0x1C]`, `[Outer+0x20]` from `[r3]`
   - Does `[r3]` also contain the pointer for `[Outer+0x4]`?

3. **Is `[Outer+0x4]` set from `[Outer+0x40]` buffer?**
   - `[Outer+0x40]` is filled from stream data
   - Does `[Outer+0x4]` point to `[Outer+0x40]`?

4. **Is `[Outer+0x4]` set from a parameter passed to object construction?**
   - Check callers of `func_0206a948`
   - Check what data is passed to `func_0206aa3c`

5. **Is `[Outer+0x4]` set conditionally later (after object creation)?**
   - Check functions between `func_0206aa3c` return and `func_020268c8` call
   - Check object linking/activation code

---

## 📋 Search Strategy

### 1. Check Malloc Zero-Initialization

**Find `func_020281d0`** and check if it:
- Zeroes allocated memory
- Or leaves it uninitialized

### 2. Check `func_0206aa3c` Call Site

**In `func_02069ffc`** (line 128148):
```assembly
bl func_0206aa3c    ; func_0206aa3c(r0=Outer, r1=?, r2=?, r3=?, stack params)
```

**What are the parameters?** Especially `r3` which `func_02068140` uses!

### 3. Search for Writes to `[Outer+0x4]`

**Search pattern**: `str .* [r?, #0x4]` where `r?` holds Outer object pointer

**Functions to check**:
- `func_0206a948` and its callers
- `func_0206aa3c` and its callers
- Functions between object creation and `func_020268c8` call

### 4. Check Buffer Initialization

**`func_0206cd08`** initializes buffer at `[Outer+0x40]`:
- Does it also set `[Outer+0x4]` to point to that buffer?

---

## 📊 Current Status

**Progress**: ~90% complete
- ✅ Understood Outer/Sub struct relationship
- ✅ Re-annotated functions with correct bases
- ✅ Found that `[Outer+0x4]` must be set before `func_020676d8`
- ❌ **Missing: Initial `[Outer+0x4]` assignment**

**Next Action**: Find where `[Outer+0x4]` is set - likely:
1. From `[Outer+0x40]` buffer pointer
2. From `r3` parameter in `func_02068140` call
3. From a parameter passed to object construction
4. Set conditionally after object creation

---

**Status**: Ready for ChatGPT analysis - need help finding `[Outer+0x4]` assignment with corrected base understanding

