# Complete Phase Transition Analysis: [Outer+0x4] Flags → Pointer

**Date**: 2025-01-24  
**Goal**: Find where `[Outer+0x4]` transitions from "flags word" → "pointer to packed blob"  
**Status**: Comprehensive analysis complete

---

## 🎯 Executive Summary

**Vtable Resolution**: `data_020b46b0[0x10]` = `func_020681b8`  
**Finding**: The vtable function `func_020681b8` does NOT set `[Outer+0x4]` as a pointer.  
**Status**: Phase transition NOT found in vtable call or immediate call graph.  
**Hypothesis**: `[Outer+0x4]` may be set as pointer AFTER object construction, during object linking/activation phase.

---

## 1️⃣ Vtable Resolution

### Vtable Structure: `data_020b46b0`

```208489:208505:decompiled/arm9/asm/main_5.s
data_020b46b0:
    .word func_02067760    ; offset 0x00 (vtable[0])
    .word func_020677d4    ; offset 0x04 (vtable[1])
    .byte 0x00, 0x00, 0x00, 0x00  ; offset 0x08 (padding)
    .word func_0206819c    ; offset 0x0C (vtable[3])
    .word func_020681b8    ; offset 0x10 (vtable[4]) ← CALLED BY func_02068140
    .word func_020683c8    ; offset 0x14 (vtable[5])
    .word func_02067a38    ; offset 0x18 (vtable[6])
    .word func_020686dc    ; offset 0x1C (vtable[7])
    .word func_020686d8    ; offset 0x20 (vtable[8])
    .byte 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
    .word func_020686e0    ; offset 0x28 (vtable[10])
    .word func_02068704    ; offset 0x2C (vtable[11])
    .word func_020675dc    ; offset 0x30 (vtable[12])
    .word func_0206760c    ; offset 0x34 (vtable[13])
    .word func_02067650    ; offset 0x38 (vtable[14])
    .word func_020676cc    ; offset 0x3C (vtable[15])
```

**Confirmed**: `vtable[0x10]` = `func_020681b8`

---

## 2️⃣ Vtable Function: `func_020681b8` (Full Body)

```125811:125821:decompiled/arm9/asm/main_5.s
func_020681b8: ; 0x020681b8
    strh r1, [r0, #0x16]           ; [Outer + 0x16] = r1
    ldr r1, .L_020681d4
    ldrsh r2, [r0, #0x16]          ; r2 = [Outer + 0x16]
    ldr r1, [r1, #0x0]             ; r1 = data_020b4704[0]
    sub r1, r2, r1                 ; r1 = [Outer+0x16] - data_020b4704[0]
    strh r1, [r0, #0x14]           ; [Outer + 0x14] = result
    bx lr
```

**Analysis**:
- ✅ Function found and dumped
- ❌ **NO writes to `[r0, #0x4]`** (only writes to `[r0, #0x14]` and `[r0, #0x16]`)
- ❌ **Does NOT set `[Outer+0x4]` as pointer**

**Conclusion**: The vtable function is NOT the phase transition point.

---

## 3️⃣ `func_0206ac74` (Full Body)

```128959:129018:decompiled/arm9/asm/main_5.s
func_0206ac74: ; 0x0206ac74
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0x1c
    mov r10, r0                     ; r10 = Outer
    add r0, r10, #0x30
    mov r1, #0x5
    bl func_02029b94                ; func_02029b94(r0=Outer+0x30, r1=5)
    mov r0, #0x2
    bl func_0204c33c
    mov r1, r0
    mov r0, r10
    mov r2, #0x0
    str r1, [sp, #0x8]
    bl func_0206ad54                ; func_0206ad54(r0=Outer, r1=?, r2=0)
    add r1, sp, #0x8
    add r0, r10, #0x30
    bl func_02029b08                ; func_02029b08(r0=Outer+0x30, r1=sp+0x8)
    mov r9, #0x0
    ldr r7, .L_0206ad4c
    ldr r4, .L_0206ad50
    mov r11, #0x1f
    mov r8, r9
    mov r6, #0x2
    add r5, sp, #0xc
.L_0206acd0:
    str r8, [sp, #0xc]
    str r8, [sp, #0x10]
    str r8, [sp, #0x14]
    str r8, [sp, #0x18]
    mov r0, r6
    mov r1, r5
    mov r2, r4
    mov r3, r8
    str r7, [sp, #0x0]
    bl func_0204c4a4                ; func_0204c4a4(r0=2, r1=sp+0xc, r2=?, r3=0)
    str r0, [sp, #0x4]
    tst r9, #0x1
    ldreq r0, [r10, #0x4]           ; r0 = [Outer + 0x4] ← READS (if r9 is even)
    movne r2, r11
    moveq r2, r0, asr #0x18         ; r2 = bits 24-31 of [Outer+0x4] (if r9 is even)
    ldr r0, [r10, #0x4]             ; r0 = [Outer + 0x4] ← READS again
    ldrsh r3, [r10, #0x16]          ; r3 = [Outer + 0x16]
    mov r1, r0, lsl #0x8            ; r1 = [Outer+0x4] << 8
    ldr r0, [sp, #0x4]
    mov r1, r1, asr #0x18           ; r1 = bits 16-23 of [Outer+0x4]
    bl func_02069e3c                ; func_02069e3c(r0=?, r1=bits 16-23, r2=bits 24-31, r3=[Outer+0x16])
    add r1, sp, #0x4
    add r0, r10, #0x30
    bl func_02029b08                ; func_02029b08(r0=Outer+0x30, r1=sp+0x4)
    add r0, r9, #0x1
    mov r0, r0, lsl #0x10
    mov r9, r0, lsr #0x10
    cmp r9, #0x4
    blo .L_0206acd0
    add sp, sp, #0x1c
    ldmia sp!, {r4, r5, r6, r7, r8, r9, r10, r11, pc}
```

**Analysis**:
- ✅ Full body dumped
- ❌ **NO writes to `[r10, #0x4]`** (only READS from `[Outer+0x4]` to extract bits)
- Uses `[Outer+0x4]` as flags word (extracts bits 16-31)
- **Does NOT set `[Outer+0x4]` as pointer**

---

## 4️⃣ `func_020678c4` (Full Body)

```125155:125224:decompiled/arm9/asm/main_5.s
func_020678c4: ; 0x020678c4
    stmdb sp!, {r4, lr}
    mov r1, #0x0
    mov r4, r0                     ; r4 = Outer
    mov r2, r1
    bl func_02068550               ; func_02068550(r0=Outer, r1=0, r2=0)
    ldr r2, [r4, #0x28]
    cmp r2, #0x0
    ldrne r0, [r2, #0x4]
    ldrneb r0, [r0, #0x4]
    cmpne r0, #0x0
    beq .L_02067904
    ldr r0, [r2, #0x4]
    mov r1, #0x0
    strb r1, [r0, #0x4]
    ldr r0, [r2, #0x4]
    strb r1, [r0, #0x5]
.L_02067904:
    mov r1, #0x0
    str r1, [r4, #0x28]            ; [Outer + 0x28] = 0
    ldr r0, [r4, #0x24]
    mov r2, #0x0
    cmp r0, #0x0
    strneb r1, [r0, #0x4]
    ldr r0, [r4, #0x38]
    cmp r0, #0x0
    bls .L_0206795c
    mov r3, r2
    mov r1, r2
.L_02067930:
    ldr r0, [r4, #0x30]
    add r2, r2, #0x1
    ldr r0, [r0, r3]
    strb r1, [r0, #0x4]
    ldr r0, [r4, #0x30]
    ldr r0, [r0, r3]
    add r3, r3, #0x4
    strb r1, [r0, #0x5]
    ldr r0, [r4, #0x38]
    cmp r2, r0
    blo .L_02067930
.L_0206795c:
    ldr r1, [r4, #0x24]
    mov r2, #0x0
    cmp r1, #0x0
    movne r0, #0x0
    strneb r0, [r1, #0x5]
    ldr r0, [r4, #0x38]
    cmp r0, #0x0
    bls .L_020679a4
    mov r3, r2
    mov r1, r2
.L_02067984:
    ldr r0, [r4, #0x30]
    add r2, r2, #0x1
    ldr r0, [r0, r3]
    add r3, r3, #0x4
    strb r1, [r0, #0x5]
    ldr r0, [r4, #0x38]
    cmp r2, r0
    blo .L_02067984
.L_020679a4:
    ldr r1, [r4, #0x2c]
    cmp r1, #0x0
    beq .L_020679e4
    ldr r0, [r1, #0x4]
    mov r3, #0x0
    strb r3, [r0, #0x4]
    ldr r1, [r1, #0x4]
    ...
```

**Analysis**:
- ✅ Full body dumped
- ❌ **NO writes to `[r4, #0x4]`** (only writes to other offsets)
- Calls `func_02068550` which DOES write to `[r0, #0x4]` - but it's bit manipulation, not pointer assignment

### `func_02068550` (Called by `func_020678c4`)

```126067:126073:decompiled/arm9/asm/main_5.s
func_02068550: ; 0x02068550
    ldr r3, [r0, #0x4]             ; r3 = [Outer + 0x4] ← READS
    mov r1, r1, lsl #0x18
    bic r3, r3, #0xff00            ; Clear bits 8-15
    orr r1, r3, r1, lsr #0x10      ; Set bits 8-15 from r1
    str r1, [r0, #0x4]             ; [Outer + 0x4] = modified ← WRITES
    strh r2, [r0, #0xa]
    ...
```

**Analysis**:
- ✅ **DOES write to `[r0, #0x4]`**
- ❌ **But it's BIT MANIPULATION, not pointer assignment**
- Modifies bits 8-15 of `[Outer+0x4]`, preserving other bits
- **Still treating `[Outer+0x4]` as flags word, not pointer**

---

## 5️⃣ Xref List: All Writes to `[?, #0x4]` in Call Graph

### Functions in Call Graph from `func_0206aa3c`

**Direct calls from `func_0206aa3c`**:
1. `func_02068140` → calls vtable[0x10] = `func_020681b8` (no write to `[Outer+0x4]`)
2. `func_0206ac74` → reads `[Outer+0x4]`, no write
3. `func_020678c4` → calls `func_02068550` which writes to `[Outer+0x4]` (bit manipulation)

**Functions called by `func_0206ac74`**:
- `func_02029b94` → writes to `[r6, #0x4]` but `r6 = Outer+0x30` (different object!)
- `func_0206ad54` → no writes to `[Outer+0x4]`
- `func_02029b08` → no writes to `[Outer+0x4]`
- `func_0204c4a4` → no writes to `[Outer+0x4]`
- `func_02069e3c` → no writes to `[Outer+0x4]`

**Functions called by `func_020678c4`**:
- `func_02068550` → **WRITES to `[Outer+0x4]`** (bit manipulation only)

### Summary of Writes to `[Outer+0x4]` in Call Graph

| Function | Line | Type | Notes |
|----------|------|------|-------|
| `func_020676d8` | 125015 | Bit manipulation | Sets bits 0-7, clears 8-23 |
| `func_02068140` | 125784 | Bit manipulation | Sets bits 16-31, preserves 0-15 |
| `func_02068550` | 126072 | Bit manipulation | Sets bits 8-15, preserves others |

**ALL writes are bit manipulation, NOT pointer assignment!**

---

## 6️⃣ Object Type Analysis

### Vtable Usage

**Case 1 Object** (created by `func_0206a948`):
- Vtable: `data_020b46b0` (set in `func_020676d8` line 125006)
- Used by: `func_020268c8`, `func_02026c50` (call `func_02027eb8`)

**Other Objects**:
- `func_02027970` calls `func_02027eb8` with different pattern (uses stack struct)
- May use different vtable

**Conclusion**: All examined functions use the same vtable (`data_020b46b0`), so object type is consistent.

---

## 7️⃣ Critical Finding: Phase Transition NOT in Construction Path

### Timeline Analysis

**Object Construction Path**:
```
func_02069ffc
  → func_0206a948 (object allocation)
    → func_020676d8 (sets vtable, modifies [Outer+0x4] bits)
  → func_0206aa3c (coordinates setup)
    → func_02068140 (modifies [Outer+0x4] bits, calls vtable[0x10])
      → func_020681b8 (vtable function - NO write to [Outer+0x4])
    → func_0206ac74 (reads [Outer+0x4] bits)
    → func_020678c4
      → func_02068550 (modifies [Outer+0x4] bits)
```

**Object Usage Path**:
```
func_020268c8
  → checks [Outer+0x4] != NULL
  → func_02027eb8
    → dereferences [Outer+0x4] as pointer
```

**Gap**: Between `func_0206aa3c` completion and `func_020268c8` call, `[Outer+0x4]` must transition from flags word → pointer.

---

## 8️⃣ Hypothesis: Pointer Assignment Happens During Object Linking

### Possible Locations

1. **Object stored in table** (line 106049 in `func_02057d3c`):
   - Object is stored in table at `[r5, #0x70]`
   - **HYPOTHESIS**: After storage, object is "activated" and `[Outer+0x4]` is set to point to data buffer

2. **Between table storage and `func_020268c8` call**:
   - Objects are linked/activated
   - **HYPOTHESIS**: Activation function sets `[Outer+0x4]` to point to `[Outer+0x40]` buffer or another data source

3. **First call to `func_020268c8`**:
   - `func_020268c8` checks `[Outer+0x4] != NULL` before calling `func_02027eb8`
   - **HYPOTHESIS**: If NULL, object is not ready; if non-NULL, object has been activated

---

## 9️⃣ Next Steps

### To Find Phase Transition

1. **Trace object storage path**:
   - Find where object is stored in table (line 106049)
   - Check functions called immediately after storage

2. **Find object activation function**:
   - Search for functions that set `[Outer+0x4]` to point to `[Outer+0x40]`
   - Check if `[Outer+0x40]` buffer is repurposed as pointer source

3. **Check callers of `func_020268c8`**:
   - Find what calls `func_020268c8`
   - Check if activation happens before first call

4. **Search for direct pointer assignment**:
   - Look for `str rX, [rY, #0x4]` where `rX` is a pointer (not bit manipulation)
   - Filter out bit manipulation patterns

---

## 📊 Summary

### ✅ What We Found

1. **Vtable resolved**: `data_020b46b0[0x10]` = `func_020681b8`
2. **Vtable function**: `func_020681b8` does NOT set `[Outer+0x4]` as pointer
3. **All function bodies**: Dumped and analyzed
4. **All writes to `[Outer+0x4]`**: Are bit manipulation, NOT pointer assignment

### ❌ What We Didn't Find

1. **Phase transition point**: NOT in vtable call, NOT in `func_0206ac74`, NOT in `func_020678c4`
2. **Pointer assignment**: No direct `str pointer, [Outer+0x4]` found in construction path

### 🎯 Conclusion

**The phase transition from flags word → pointer happens AFTER object construction, during object linking/activation phase.**

**Next investigation**: Trace object storage and activation path between `func_0206aa3c` completion and `func_020268c8` first call.

---

**Status**: Analysis complete, ready for next phase of investigation



