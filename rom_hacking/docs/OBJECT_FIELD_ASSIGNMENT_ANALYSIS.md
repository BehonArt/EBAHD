# Object Field Assignment Analysis: Finding Where Fields Are Set

**Date**: 2025-01-20  
**Goal**: Find where `[obj+0x18]`, `[obj+0x48]`, `[obj+0x68]`, and `[obj+0x6A]` are written  
**Context**: These fields control the safety constraints for `[obj+0x60]` (payload[8]/record0[2])

---

## ✅ A) Call Sites of `func_02027e5c`

### Call Site 1: `func_020268c8` (0x020268c8)

**Full Function Body**:
```44468:44497:decompiled/arm9/asm/main_5.s
    arm_func_start func_020268c8
func_020268c8: ; 0x020268c8
    stmdb sp!, {r3, r4, r5, lr}
    sub sp, sp, #0xa0
    mov r4, r0
.L_020268d4:
    ldr r2, [r4, #0x8]
    cmp r2, #0x0
    beq .L_020268ec
    ldrb r0, [r2, #0x0]
    tst r0, #0x80
    beq .L_02026930
.L_020268ec:
    mov r1, r4
    add r0, r4, #0x18
    bl func_02027e5c
    mov r1, r4
    bl func_020267a4
    ldr r0, [r4, #0x4]
    cmp r0, #0x0
    addeq sp, sp, #0xa0
    moveq r0, #0xff
    ldmeqia sp!, {r3, r4, r5, pc}
    mov r1, r4
    add r0, r4, #0x18
    bl func_02027eb8
    ldr r0, [r4, #0x8]
    cmp r0, #0x0
    beq .L_020268d4
    b .L_02026c00
```

**Key Observations**:
- Calls `func_02027e5c` with `r0 = r4 + 0x18` (object + 0x18)
- Calls `func_02027eb8` right after (which sets fields)
- Loop structure suggests this is called repeatedly during object processing

### Call Site 2: `func_02026c50` (0x02026c50)

**Full Function Body** (first part):
```44724:44750:decompiled/arm9/asm/main_5.s
func_02026c50: ; 0x02026c50
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0xa4
    mov r9, r0
    mov r8, r1
    str r2, [sp, #0x0]
.L_02026c64:
    ldr r2, [r8, #0x8]
    cmp r2, #0x0
    bne .L_02026cac
    mov r0, r9
    mov r1, r8
    bl func_02027e5c
    mov r1, r8
    bl func_020267a4
    ldr r0, [r8, #0x4]
    cmp r0, #0x0
    bne .L_02026c94
    bl func_02027c74
.L_02026c94:
    mov r0, r9
    mov r1, r8
    bl func_02027eb8
    ldr r2, [r8, #0x8]
    cmp r2, #0x0
    beq .L_02026c64
```

**Key Observations**:
- Similar pattern: calls `func_02027e5c` then `func_02027eb8`
- Loop structure with conditional branching

---

## ✅ B) Field Assignment Functions

### PROVEN: `func_02027eb8` Sets Multiple Fields

**Full Function Body**:
```46101:46146:decompiled/arm9/asm/main_5.s
    .global func_02027eb8
    arm_func_start func_02027eb8
func_02027eb8: ; 0x02027eb8
    stmdb sp!, {r4, r5, r6, lr}
    ldr r1, [r1, #0x4]
    mov r6, r0
    ldrb r0, [r1, #0x0]
    ands r4, r0, #0x40
    movne r2, #0x1
    moveq r2, #0x0
    strb r2, [r6, #0x6b]
    tst r0, #0x20
    movne r2, #0x1
    moveq r2, #0x0
    ands r5, r0, #0x80
    movne r0, #0x1
    strb r2, [r6, #0x6a]
    moveq r0, #0x0
    strb r0, [r6, #0x6c]
    ldrb r2, [r1, #0x1]
    add r0, r1, #0x2
    add r1, r6, #0x60
    mov r2, r2, lsl #0x4
    strh r2, [r6, #0x68]
    ldrh r2, [r6, #0x68]
    orr r2, r2, #0x4000
    strh r2, [r6, #0x68]
    bl func_020266b4
    cmp r4, #0x0
    beq .L_02027f2c
    add r1, r6, #0x64
    bl func_020266b4
.L_02027f2c:
    cmp r4, #0x0
    beq .L_02027f4c
    cmp r5, #0x0
    ldrne r0, [r6, #0x38]
    strne r0, [r6, #0x18]
    ldreq r0, [r6, #0x48]
    streq r0, [r6, #0x18]
    ldmia sp!, {r4, r5, r6, pc}
.L_02027f4c:
    ldr r0, [r6, #0x14]
    str r0, [r6, #0x18]
    ldmia sp!, {r4, r5, r6, pc}
    arm_func_end func_02027eb8
```

**Field Assignments**:
- **`[obj+0x6A]`** (line 46117): Set from bit 0x20 of `[r1, #0x0]` (from `[obj+0x4]`)
- **`[obj+0x68]`** (line 46124): Set from `[r1, #0x1]` shifted left by 4, then OR'd with 0x4000
- **`[obj+0x60]`** (line 46128): Set via `func_020266b4` (variable-length encoded value)
- **`[obj+0x18]`** (lines 46137-46144): Conditionally set from:
  - `[obj+0x38]` if `r4 != 0` and `r5 != 0`
  - `[obj+0x48]` if `r4 != 0` and `r5 == 0`
  - `[obj+0x14]` if `r4 == 0`

### PROVEN: `func_020266b4` Reads Variable-Length Encoded Value

**Full Function Body**:
```44308:44348:decompiled/arm9/asm/main_5.s
    arm_func_start func_020266b4
func_020266b4: ; 0x020266b4
    stmdb sp!, {r4, lr}
    ldrb r2, [r0, #0x0]
    tst r2, #0x1
    bne .L_020266d4
    mov r2, r2, lsr #0x1
    str r2, [r1, #0x0]
    add r0, r0, #0x1
    ldmia sp!, {r4, pc}
.L_020266d4:
    tst r2, #0x2
    ldrb r4, [r0, #0x1]
    bne .L_020266f4
    mov r2, r2, lsr #0x2
    orr r2, r4, r2, lsl #0x8
    str r2, [r1, #0x0]
    add r0, r0, #0x2
    ldmia sp!, {r4, pc}
.L_020266f4:
    tst r2, #0x4
    ldrb lr, [r0, #0x2]
    bne .L_0202671c
    mov r3, r2, lsr #0x3
    mov r2, r4, lsl #0x8
    orr r2, r2, r3, lsl #0x10
    orr r2, lr, r2
    str r2, [r1, #0x0]
    add r0, r0, #0x3
    ldmia sp!, {r4, pc}
.L_0202671c:
    ldrb ip, [r0, #0x3]
    mov r3, r2, lsr #0x3
    mov r2, r4, lsl #0x10
    orr r2, r2, r3, lsl #0x18
    orr r2, r2, lr, lsl #0x8
    orr r2, ip, r2
    str r2, [r1, #0x0]
    add r0, r0, #0x4
    ldmia sp!, {r4, pc}
    arm_func_end func_020266b4
```

**What it does**:
- Reads a variable-length encoded value from `[r0]` (pointer)
- Stores decoded value to `[r1]` (destination, which is `obj+0x60`)
- Encoding: 1-4 bytes depending on bits 0-2 of first byte
- Advances pointer by 1-4 bytes

---

## ⚠️ C) Where `[obj+0x48]` is Set (Needs More Tracing)

**Found writes to `[obj+0x48]`**:
- Line 47626: `str r0, [r4, #0x48]` in `func_020290dc` (constant 0x199)
- Line 15699-15701: Conditional assignment in another function
- Multiple other locations (likely different object types)

**For case 1 object** (created by `func_0206a948`):
- `func_0206a948` does NOT set `[obj+0x48]` directly
- `func_0206aa3c` reads `[r5, #0x48]` at lines 128816 and 128830
- **HYPOTHESIS**: `[obj+0x48]` is set during object initialization (possibly in `func_020676d8` or `func_02068140`)
- **OR**: It's set from data at `[obj+0x4]` which comes from SEQ parsing

**Key Finding**: In `func_02027eb8`, `[obj+0x18]` can be set FROM `[obj+0x48]` (line 46139), suggesting `[obj+0x48]` is set before `func_02027eb8` is called.

---

## 📊 Summary: Field Assignment Chain

### PROVEN Field Sources

1. **`[obj+0x6A]`**: 
   - Set in `func_02027eb8` (line 46117)
   - From bit 0x20 of `[[obj+0x4], #0x0]`
   - **This is the flag that controls the -0x10 bias!**

2. **`[obj+0x68]`**: 
   - Set in `func_02027eb8` (line 46124)
   - From `[[obj+0x4], #0x1]` shifted left by 4, OR'd with 0x4000
   - **This is the bitmask for which slots are enabled!**

3. **`[obj+0x60]`**: 
   - Set in `func_02027eb8` via `func_020266b4` (line 46128)
   - Variable-length encoded value from `[[obj+0x4], #0x2]` onwards
   - **This is payload[8]/record0[2] after parsing!**

4. **`[obj+0x18]`**: 
   - Set in `func_02027eb8` (lines 46137-46144)
   - Conditionally from `[obj+0x38]`, `[obj+0x48]`, or `[obj+0x14]`
   - **This is the base pointer for the buffer!**

5. **`[obj+0x48]`**: 
   - Set during object construction (likely in `func_0206a948`)
   - Used as max value for clamping `[obj+0x60]` in `func_0206aa3c`
   - **This is the buffer size/limit!**

---

## 🎯 Critical Finding: `[obj+0x60]` is Byte-Based

**Evidence from `func_02027e5c`**:
- Line 46083: `add r1, r1, ip` where `ip = [obj+0x60]`
- This adds directly to `[obj+0x18]` (base pointer)
- **No `lsl #2` or word multiplication** → **Confirmed: byte offset!**

---

## 🔍 Next Steps

1. **Find where `[obj+0x48]` is set for case 1 objects** - check `func_0206a948`
2. **Trace `[obj+0x4]` back to SEQ data** - find where this pointer comes from
3. **Map SEQ bytes to field assignments** - correlate with parse layout

---

**Status**: Field assignment functions identified, need to trace back to SEQ source

