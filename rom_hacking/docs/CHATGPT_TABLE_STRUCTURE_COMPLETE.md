# ChatGPT: Complete Table Structure Analysis

**Date**: 2025-01-24  
**Goal**: Identify table structure, entry layout, and search key meaning  
**Status**: Analysis complete with critical findings

---

## 1️⃣ `func_02027f58` - Table Locator

### Full Function Body

```46149:46159:decompiled/arm9/asm/main_5.s
func_02027f58: ; 0x02027f58
    ldr r2, .L_02027f70
    ldr r1, .L_02027f74
    str r2, [r0, #0xc]              ; [Outer+0xC] = __sinit_020a7380
    str r1, [r0, #0x10]             ; [Outer+0x10] = __sinit_020a7380
    mov r0, #0x1
    bx lr
.L_02027f70: .word __sinit_020a7380
.L_02027f74: .word __sinit_020a7380
```

### Key Finding

**Sets both range start and end to `__sinit_020a7380`**:
- `[Outer+0xC] = __sinit_020a7380` (table base / range start)
- `[Outer+0x10] = __sinit_020a7380` (range end)

**Note**: `__sinit_020a7380` is actually a **function** (static initializer), not a data table! This suggests `func_02027f58` might be a stub or the table is located elsewhere.

---

## 2️⃣ `func_02026740` - Binary Search

### Full Function Body

```44351:44381:decompiled/arm9/asm/main_5.s
func_02026740: ; 0x02026740
    stmdb sp!, {r4, r5, r6, lr}
    subs r6, r1, #0x1               ; r6 = count - 1 (high index)
    mov r5, #0x0                    ; r5 = 0 (low index)
    bmi .L_0202679c                ; If count <= 0, return NULL
    mov r1, #0xc                   ; r1 = 0xC (entry size = 12 bytes)
.L_02026754:                       ; Binary search loop
    add r3, r5, r6                 ; r3 = low + high
    mov r4, r3, asr #0x1           ; r4 = (low + high) / 2 (midpoint index)
    mul r3, r4, r1                 ; r3 = midpoint * 0xC (byte offset to entry)
    ldr ip, [r0, r3]               ; ip = [table_base + offset] = [entry+0x0] ← LOADS FIRST FIELD!
    add lr, r0, r3                 ; lr = table_base + offset (pointer to entry)
    cmp r2, ip                     ; Compare search key (r2) with [entry+0x0]
    sublo r6, r4, #0x1             ; If key < [entry+0x0], search lower half
    blo .L_02026794
    ldr r3, [lr, #0x4]             ; r3 = [entry+0x4] (flags/range size)
    bic r3, r3, #0x1               ; r3 = [entry+0x4] & ~1 (clear bit 0)
    add r3, ip, r3                 ; r3 = [entry+0x0] + ([entry+0x4] & ~1) ← RANGE END!
    cmp r2, r3                     ; Compare search key with range end
    addhi r5, r4, #0x1             ; If key > range_end, search upper half
    bhi .L_02026794
    mov r0, lr                     ; Found! Return pointer to entry
    ldmia sp!, {r4, r5, r6, pc}
.L_02026794:
    cmp r5, r6                     ; Check if search exhausted
    ble .L_02026754                ; If low <= high, continue search
.L_0202679c:
    mov r0, #0x0                   ; Not found, return NULL
    ldmia sp!, {r4, r5, r6, pc}
```

### Key Findings

1. **Entry Size**: 12 bytes (0xC)

2. **Entry Structure**:
   - `[entry+0x0]` = **Range start** (compared with search key)
   - `[entry+0x4]` = **Flags + Range size** (bit 0 is flag, rest is range size)
   - `[entry+0x8]` = **Pointer or inline data**

3. **Search Algorithm**:
   - **Range-based binary search**
   - Each entry represents a range: `[start, start + size]`
   - **Comparison**:
     - If `key < [entry+0x0]`: search lower
     - If `key >= [entry+0x0]` AND `key <= [entry+0x0] + ([entry+0x4] & ~1)`: **FOUND!**
     - If `key > [entry+0x0] + ([entry+0x4] & ~1)`: search higher

4. **What the search key represents**:
   - The search key (`r2`) is compared with `[entry+0x0]` (range start)
   - If the key falls within the range, the entry matches
   - **This suggests the search key is an address/offset/value that must fall within a range!**

---

## 3️⃣ Table Entry Layout (Confirmed)

### Structure

```
Entry (12 bytes):
  [entry+0x0] = Range start (u32) - compared with search key, also used as vtable pointer
  [entry+0x4] = Flags + Range size (u32):
                - Bit 0: Inline flag (1 = inline blob, 0 = pointer)
                - Bits 1-31: Range size (when bit 0 cleared)
  [entry+0x8] = Pointer or inline data (u32):
                - If bit 0 of [entry+0x4] is set: inline blob starts here
                - If bit 0 of [entry+0x4] is clear: pointer to blob
```

### Usage in `func_020267a4`

```44411:44416:decompiled/arm9/asm/main_5.s
    ldr r1, [r0, #0x4]              ; r1 = [entry+0x4] (flags + range size)
    tst r1, #0x1                    ; Check bit 0 (inline flag)
    addne r1, r0, #0x8              ; If set, r1 = entry+0x8 (inline blob)
    ldreq r1, [r0, #0x8]            ; If clear, r1 = [entry+0x8] (pointer to blob)
    str r1, [r9, #0x4]              ; [Outer+0x4] = blob pointer
    ldr r1, [r0, #0x0]              ; r1 = [entry+0x0] (range start/vtable pointer)
    str r1, [r9, #0x0]              ; [Outer+0x0] = vtable pointer
```

**Key Insight**: `[entry+0x0]` is BOTH:
- The range start (for binary search comparison)
- The vtable pointer (stored to `[Outer+0x0]`)

**This makes sense if the range start IS the vtable pointer address!**

---

## 4️⃣ How `func_020267a4` Uses the Range

### Call to `func_02026740`

```44399:44407:decompiled/arm9/asm/main_5.s
    ldr r0, [r9, #0xc]              ; r0 = [Outer+0xC] (table base, set by func_02027f58)
    ldr r1, [r9, #0x10]             ; r1 = [Outer+0x10] (range end, set by func_02027f58)
    ldr r3, .L_020268a8
    sub r5, r1, r0                  ; r5 = range_size = [Outer+0x10] - [Outer+0xC]
    smull r2, r1, r3, r5            ; Calculate midpoint: r1 = (range_size * 0x2AAAAAAB) >> 32
    mov r3, r5, lsr #0x1f
    mov r2, r4                      ; r2 = search key ([Outer+0x10] from caller parameter)
    add r1, r3, r1, asr #0x1       ; r1 = midpoint index
    bl func_02026740                ; func_02026740(r0=table_base, r1=midpoint, r2=key)
```

### Critical Issue

**If `func_02027f58` sets both `[Outer+0xC]` and `[Outer+0x10]` to `__sinit_020a7380`**:
- `range_size = __sinit_020a7380 - __sinit_020a7380 = 0`
- Binary search would have count = 0 and immediately return NULL!

**This suggests**:
1. `func_02027f58` is a stub that's supposed to be overridden
2. The range is set elsewhere before `func_02027f58` is called
3. `__sinit_020a7380` is not actually the table base (maybe it's a function that returns the table?)

---

## 5️⃣ What is `[Outer+0x10]`?

### In `func_020267a4` Call

**From `func_020268c8`**:
```44484:44485:decompiled/arm9/asm/main_5.s
    mov r1, r4                      ; r1 = Outer
    bl func_020267a4                ; func_020267a4(r0=[Outer+0x10], r1=Outer)
```

**So `r0 = [Outer+0x10]` is the search key!**

### What Could It Be?

**Hypothesis 1**: `[Outer+0x10]` is an address/offset that must fall within a range defined by table entries.

**Hypothesis 2**: `[Outer+0x10]` is set during object creation from SEQ data.

**Hypothesis 3**: `[Outer+0x10]` is a resource ID or index that maps to a table entry.

**Need to find**: Where is `[Outer+0x10]` set during object creation?

---

## 6️⃣ Summary

### Table Structure
- **Entry size**: 12 bytes
- **Entry layout**:
  - `[entry+0x0]` = Range start / vtable pointer
  - `[entry+0x4]` = Flags (bit 0) + Range size (bits 1-31)
  - `[entry+0x8]` = Pointer or inline blob

### Search Algorithm
- **Range-based binary search**
- Each entry defines a range: `[start, start + size]`
- Search key must fall within an entry's range to match

### Critical Questions
1. **What table is at `__sinit_020a7380`?** (It's a function, not data!)
2. **Where is `[Outer+0x10]` set?** (This is the search key)
3. **How does `func_02027f58` work?** (Sets range start == end, which breaks search!)

---

**Status**: Table structure identified, but `func_02027f58` behavior is suspicious. Need to investigate where `[Outer+0x10]` is set and what the actual table base is.



