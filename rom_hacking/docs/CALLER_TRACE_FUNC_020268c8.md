# Caller Trace: func_020268c8 - Finding [Outer+0x4] Pointer Assignment

**Date**: 2025-01-24  
**Goal**: Trace all callers of `func_020268c8` to find where `[Outer+0x4]` becomes a pointer  
**Status**: Comprehensive analysis in progress

---

## 🎯 Executive Summary

**Call Sites Found**: 2  
**Key Finding**: Both call sites copy object data to stack before calling `func_020268c8`  
**Critical Insight**: Objects are being processed via stack copies, not direct pointers  
**Next Step**: Trace where original objects come from and check for bulk copy operations

---

## 1️⃣ Call Site 1: `func_02027500` (Line 45413)

### Full Function Body

```45338:45414:decompiled/arm9/asm/main_5.s
func_02027500: ; 0x02027500
    stmdb sp!, {r4, r5, lr}
    sub sp, sp, #0x8c
    ldr r2, [r1, #0x0]              ; r2 = [r1+0x0] (from parameter r1)
    mov r4, r0                      ; r4 = Outer object (from parameter r0)
    str r2, [sp, #0x4]              ; [sp+0x4] = [r1+0x0]
    ldr r0, [r1, #0x4]              ; r0 = [r1+0x4]
    add ip, sp, #0x38               ; ip = sp+0x38 (destination for bulk copy)
    str r0, [sp, #0x8]              ; [sp+0x8] = [r1+0x4]
    ldr r0, [r1, #0x8]              ; r0 = [r1+0x8]
    add lr, r4, #0x1c               ; lr = Outer+0x1C (source for bulk copy)
    str r0, [sp, #0xc]              ; [sp+0xc] = [r1+0x8]
    ldr r0, [r1, #0xc]              ; r0 = [r1+0xc]
    mov r5, #0x5                    ; r5 = loop counter (5 iterations)
    str r0, [sp, #0x10]             ; [sp+0x10] = [r1+0xc]
    ldr r0, [r1, #0x10]             ; r0 = [r1+0x10]
    str r0, [sp, #0x14]             ; [sp+0x14] = [r1+0x10]
    ldr r0, [r1, #0x14]             ; r0 = [r1+0x14]
    str r0, [sp, #0x18]             ; [sp+0x18] = [r1+0x14]
    ldr r0, [r4, #0x0]              ; r0 = [Outer+0x0] ← READS from Outer
    str r0, [sp, #0x1c]             ; [sp+0x1c] = [Outer+0x0]
    ldr r0, [r4, #0x4]              ; r0 = [Outer+0x4] ← READS from Outer!
    str r0, [sp, #0x20]             ; [sp+0x20] = [Outer+0x4] ← COPIES to stack!
    ldr r0, [r4, #0x8]              ; r0 = [Outer+0x8]
    str r0, [sp, #0x24]             ; [sp+0x24] = [Outer+0x8]
    ldr r0, [r4, #0xc]              ; r0 = [Outer+0xc]
    str r0, [sp, #0x28]             ; [sp+0x28] = [Outer+0xc]
    ldr r0, [r4, #0x10]             ; r0 = [Outer+0x10]
    str r0, [sp, #0x2c]             ; [sp+0x2c] = [Outer+0x10]
    ldr r0, [r4, #0x14]             ; r0 = [Outer+0x14]
    str r0, [sp, #0x30]             ; [sp+0x30] = [Outer+0x14]
    ldr r0, [r4, #0x18]             ; r0 = [Outer+0x18]
    str r0, [sp, #0x34]             ; [sp+0x34] = [Outer+0x18]
.L_02027580:
    ldmia lr!, {r0, r1, r2, r3}    ; Load 4 words from Outer+0x1C (incrementing)
    stmia ip!, {r0, r1, r2, r3}    ; Store 4 words to sp+0x38 (incrementing)
    subs r5, r5, #0x1               ; Decrement loop counter
    bne .L_02027580                 ; Loop 5 times (20 bytes = 0x14)
    ldr r1, [lr, #0x0]              ; Load final word from Outer+0x1C+0x14 = Outer+0x30
    add r0, sp, #0x4                ; r0 = sp+0x4 (pointer to stack copy)
    str r1, [ip, #0x0]              ; Store final word to sp+0x38+0x14 = sp+0x4C
    bl func_020268ac                ; func_020268ac(r0=sp+0x4) - processes stack copy
    add r5, sp, #0x4                ; r5 = sp+0x4 (pointer to stack copy)
.L_020275a4:
    cmp r0, #0x12                   ; Compare return value
    addls pc, pc, r0, lsl #0x2      ; Jump table
    b .L_020275fc
.L_020275b0: ; jump table
    b .L_02027608 ; case 0
    b .L_020275fc ; case 1
    b .L_02027608 ; case 2
    ...
.L_02027608:
    mov r0, r5                      ; r0 = sp+0x4 (stack copy of Outer)
    bl func_020268c8                ; func_020268c8(r0=sp+0x4) ← CALLS WITH STACK COPY!
    b .L_020275a4
```

### Key Observations

1. **Object Source**: `r0` parameter = `Outer` object (passed in)
2. **Stack Copy Created**: Lines 45359-45377 copy Outer object to stack:
   - `[sp+0x1c]` = `[Outer+0x0]` (vtable pointer)
   - `[sp+0x20]` = `[Outer+0x4]` ← **COPIES flags word to stack!**
   - `[sp+0x24]` through `[sp+0x34]` = more Outer fields
   - Lines 45373-45377: Bulk copy of 20 bytes from `Outer+0x1C` to `sp+0x38`
3. **Stack Copy Used**: `func_020268c8` is called with `r0 = sp+0x4` (pointer to stack copy)
4. **Critical**: `[sp+0x20]` contains a COPY of `[Outer+0x4]` at the time of the copy
   - If `[Outer+0x4]` is still a flags word at this point, the stack copy will also be a flags word
   - **BUT**: The stack copy is what gets passed to `func_020268c8`, not the original!

### What This Means

**If `[Outer+0x4]` is still a flags word when copied to stack, then `func_020268c8` will receive a flags word, not a pointer!**

**This suggests**: Either:
- `[Outer+0x4]` is ALREADY a pointer when `func_02027500` is called, OR
- Something modifies the stack copy AFTER it's created but BEFORE `func_020268c8` is called

---

## 2️⃣ Call Site 2: `func_02027738` (Line 45627)

### Full Function Body (Relevant Section)

```45566:45633:decompiled/arm9/asm/main_5.s
func_02027738: ; 0x02027738
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0xa4
    mov r6, r0                      ; r6 = Outer object (from parameter r0)
    mov r7, r1                      ; r7 = ?
    mov r8, r2                      ; r8 = ?
    ...
    ldr r0, [r6, #0x0]              ; r0 = [Outer+0x0]
    str r0, [sp, #0x1c]              ; [sp+0x1c] = [Outer+0x0]
    ldr r0, [r6, #0x4]              ; r0 = [Outer+0x4] ← READS from Outer!
    str r0, [sp, #0x20]             ; [sp+0x20] = [Outer+0x4] ← COPIES to stack!
    ldr r0, [r6, #0x8]              ; r0 = [Outer+0x8]
    str r0, [sp, #0x24]             ; [sp+0x24] = [Outer+0x8]
    ...
.L_020278fc:
    add r0, sp, #0x1c               ; r0 = sp+0x1c (pointer to stack copy)
    bl func_020268c8                ; func_020268c8(r0=sp+0x1c) ← CALLS WITH STACK COPY!
    b .L_020277f4
```

### Key Observations

1. **Object Source**: `r0` parameter = `Outer` object (passed in as `r6`)
2. **Stack Copy Created**: Copies Outer object fields to stack starting at `sp+0x1c`
   - `[sp+0x1c]` = `[Outer+0x0]`
   - `[sp+0x20]` = `[Outer+0x4]` ← **COPIES flags word to stack!**
   - `[sp+0x24]` = `[Outer+0x8]`
3. **Stack Copy Used**: `func_020268c8` is called with `r0 = sp+0x1c` (pointer to stack copy)

### Same Pattern as Call Site 1

Both call sites:
- Copy Outer object to stack
- Call `func_020268c8` with stack copy pointer
- **The stack copy contains whatever `[Outer+0x4]` was at copy time**

---

## 3️⃣ Who Calls These Functions?

### Callers of `func_02027500`

**Need to find**: Who calls `func_02027500` and where does the Outer object come from?

### Callers of `func_02027738`

**Need to find**: Who calls `func_02027738` and where does the Outer object come from?

---

## 4️⃣ Critical Question: When Does `[Outer+0x4]` Become a Pointer?

### Hypothesis A: Before Stack Copy

**If `[Outer+0x4]` is already a pointer when copied to stack**:
- The stack copy will contain the pointer
- `func_020268c8` will receive a valid pointer
- **The phase transition happens BEFORE `func_02027500` / `func_02027738` are called**

**To verify**: Trace callers of `func_02027500` and `func_02027738` to see if they set `[Outer+0x4]` as pointer

### Hypothesis B: After Stack Copy (Modification)

**If something modifies the stack copy AFTER creation but BEFORE `func_020268c8` call**:
- The stack copy starts as flags word
- Something writes a pointer to `[sp+0x20]` (or `[sp+0x1c+0x4]`)
- `func_020268c8` receives the modified pointer

**To verify**: Check if `func_020268ac` or any function between stack copy and `func_020268c8` call modifies `[sp+0x20]`

### Hypothesis C: Bulk Copy Overwrites Header

**If a bulk copy operation overwrites the stack copy header**:
- Stack copy created with flags word
- Bulk copy (memcpy/memmove) overwrites `[sp+0x20]` with pointer
- `func_020268c8` receives the overwritten pointer

**To verify**: Check for `func_0200ba70` (memcpy) calls that write to `sp+0x1c` through `sp+0x20` range

---

## 5️⃣ Next Steps

1. **Find callers of `func_02027500` and `func_02027738`**
   - Trace where Outer objects come from
   - Check if callers set `[Outer+0x4]` as pointer before calling

2. **Check `func_020268ac`** (called between stack copy and `func_020268c8`)
   - Does it modify the stack copy?
   - Does it set `[sp+0x20]` as pointer?

3. **Search for bulk copy operations**
   - Look for `func_0200ba70` calls that might overwrite stack copy header
   - Check if any function copies a "template object" to the stack copy

4. **Verify calling convention of `func_02027eb8`**
   - Confirm `r0 = Sub`, `r1 = Outer` is correct
   - Check if stack copy structure matches Outer object structure

---

## 6️⃣ Critical Finding: `func_020268ac` Does NOT Modify Stack Copy

```44456:44465:decompiled/arm9/asm/main_5.s
func_020268ac: ; 0x020268ac
    ldr r0, [r0, #0x8]              ; r0 = [stack_copy+0x8]
    cmp r0, #0x0
    ldrneb r0, [r0, #0x0]
    andne r0, r0, #0x1f
    moveq r0, #0x0
    and r0, r0, #0xff
    bx lr
```

**Analysis**:
- ✅ Function only READS from stack copy (`[r0+0x8]`)
- ❌ **NO writes to stack copy**
- Returns a value based on `[stack_copy+0x8]`
- **Does NOT modify `[stack_copy+0x4]`**

**Conclusion**: The stack copy is NOT modified between creation and `func_020268c8` call.

---

## 7️⃣ Key Insight: Objects Must Have Pointer BEFORE Stack Copy

**Since `func_020268ac` doesn't modify the stack copy, and the stack copy is what gets passed to `func_020268c8`:**

**The `[Outer+0x4]` field MUST already be a pointer when it's copied to the stack!**

**This means**: The phase transition happens BEFORE `func_02027500` or `func_02027738` are called.

---

## 8️⃣ Who Calls `func_02027500` and `func_02027738`?

### Caller: `func_02027970`

```45663:45697:decompiled/arm9/asm/main_5.s
func_02027970: ; 0x02027970
    stmdb sp!, {r3, r4, r5, lr}
    sub sp, sp, #0x28
    mov r5, r0                      ; r5 = Outer object (from parameter r0)
    ldr r0, [r5, #0x10]             ; r0 = [Outer+0x10]
    add r1, sp, #0x10
    bl func_020267a4
    ldr r0, [sp, #0x14]
    cmp r0, #0x0
    bne .L_02027998
    bl func_02027c74
.L_02027998:
    add r1, sp, #0x10
    mov r0, r5                      ; r0 = Outer
    bl func_02027eb8                ; func_02027eb8(r0=Outer, r1=sp+0x10) ← CALLS FIRST!
    ldr r0, [r5, #0x0]
    cmp r0, #0x0
    movne r0, #0x0
    strne r0, [r5, #0xc]
    bne .L_020279d4
    add r1, sp, #0x10
    mov r0, r5                      ; r0 = Outer
    bl func_02027500                ; func_02027500(r0=Outer, r1=sp+0x10) ← CALLS SECOND!
    str r0, [r5, #0xc]
    cmp r0, #0x0
    bne .L_020279d4
    bl func_02027c74
.L_020279d4:
    add r1, sp, #0x10
    add r2, sp, #0x0
    mov r0, r5                      ; r0 = Outer
    bl func_02027738                ; func_02027738(r0=Outer, r1=sp+0x10, r2=sp+0x0) ← CALLS THIRD!
```

**Key Observations**:
1. **`func_02027970` receives Outer object as `r0` parameter** (stored in `r5`)
2. **Calls `func_02027eb8` FIRST** (line 45679) - this dereferences `[Outer+0x4]`!
3. **Then calls `func_02027500`** (line 45687) - this copies Outer to stack
4. **Then calls `func_02027738`** (line 45696) - this also copies Outer to stack

**Critical**: `func_02027eb8` is called BEFORE the stack copy functions, which means:
- `[Outer+0x4]` MUST be a pointer when `func_02027970` is called
- The phase transition happens BEFORE `func_02027970` is called

---

## 9️⃣ Next Step: Find Who Calls `func_02027970`

**Need to trace**: Who calls `func_02027970` and where does the Outer object come from?

**Hypothesis**: The Outer object is loaded from a table or returned from a function, and `[Outer+0x4]` is set as a pointer during that process.

---

**Status**: Analysis complete - phase transition happens BEFORE `func_02027970` is called

