# Outer/Sub Struct Rebasing Analysis

**Date**: 2025-01-24  
**Critical Insight**: We've been confusing two different object bases!  
**Goal**: Re-annotate functions with Outer/Sub bases and find `[Outer+0x4]` assignment

---

## 🎯 The Key Realization

### Two Different Object Bases

1. **Outer Object** (`Outer`): The object returned by `func_02069ffc` (0x7c bytes)
2. **Sub Object** (`Sub`): A sub-struct at `Outer + 0x18` that `func_02027eb8` operates on

### Call Site Analysis

**`func_020268c8` calls `func_02027eb8`**:
```assembly
mov r1, r4              ; r1 = Outer (outer object)
add r0, r4, #0x18       ; r0 = Outer + 0x18 = Sub
bl func_02027eb8        ; func_02027eb8(r0=Sub, r1=Outer)
```

**Inside `func_02027eb8`**:
```assembly
ldr r1, [r1, #0x4]      ; r1 = [Outer + 0x4] (loads pointer from OUTER!)
mov r6, r0              ; r6 = Sub
; ... reads from [r1] (the pointer loaded from [Outer+0x4]) ...
strb r2, [r6, #0x6b]    ; [Sub + 0x6B] = [Outer + 0x83]
strb r2, [r6, #0x6a]    ; [Sub + 0x6A] = [Outer + 0x82]
strh r2, [r6, #0x68]    ; [Sub + 0x68] = [Outer + 0x80]
; ... stores to [r6 + 0x60] = [Sub + 0x60] = [Outer + 0x78]
```

**So the fields we've been calling `[obj+0x6A]`, etc. are actually**:
- `[obj+0x6A]` = `[Sub + 0x6A]` = `[Outer + 0x82]`
- `[obj+0x68]` = `[Sub + 0x68]` = `[Outer + 0x80]`
- `[obj+0x60]` = `[Sub + 0x60]` = `[Outer + 0x78]`
- `[obj+0x18]` = `[Sub + 0x18]` = `[Outer + 0x30]`

**And `[obj+0x4]` that we've been searching for is actually**:
- `[Outer + 0x4]` - the pointer that `func_02027eb8` loads!

---

## ✅ Re-annotated Functions

### `func_02027e5c` (Full Body with Outer/Sub)

**Call**: `func_02027e5c(r0=Sub, r1=Outer)` where `Sub = Outer + 0x18`

```46072:46099:decompiled/arm9/asm/main_5.s
func_02027e5c: ; 0x02027e5c
    stmdb sp!, {r4, lr}
    ldrb r1, [r0, #0x6a]           ; r1 = [Sub + 0x6A] = [Outer + 0x82]
    ldr ip, [r0, #0x60]             ; ip = [Sub + 0x60] = [Outer + 0x78]
    mov r4, #0xf
    cmp r1, #0x0
    ldr r1, [r0, #0x18]             ; r1 = [Sub + 0x18] = [Outer + 0x30]
    movne r2, #0x10
    moveq r2, #0x0
    add r1, r1, ip                  ; r1 = [Outer+0x30] + [Outer+0x78]
    sub lr, r1, r2                  ; lr = ([Outer+0x30] + [Outer+0x78]) - bias
    mov r3, #0x1
.L_02027e88:
    ldrh r1, [r0, #0x68]            ; r1 = [Sub + 0x68] = [Outer + 0x80]
    tst r1, r3, lsl r4
    ldrne r2, [lr, #-0x4]!          ; Read from buffer (backwards)
    addne r1, r0, r4, lsl #0x2
    strne r2, [r1, #0x1c]           ; [Sub + 0x1C + i*4] = [Outer + 0x34 + i*4]
    subs r4, r4, #0x1
    bpl .L_02027e88
    ldr r1, [r0, #0x18]             ; r1 = [Sub + 0x18] = [Outer + 0x30]
    add r1, r1, ip                  ; r1 = [Outer+0x30] + [Outer+0x78]
    str r1, [r0, #0x14]             ; [Sub + 0x14] = [Outer + 0x2C]
    ldr r0, [r0, #0x54]             ; r0 = [Sub + 0x54] = [Outer + 0x6C]
    ldmia sp!, {r4, pc}
```

**Key Fields**:
- `[Sub + 0x6A]` = `[Outer + 0x82]` - flag for -0x10 bias
- `[Sub + 0x60]` = `[Outer + 0x78]` - byte offset (payload[8])
- `[Sub + 0x18]` = `[Outer + 0x30]` - buffer base pointer
- `[Sub + 0x68]` = `[Outer + 0x80]` - bitmask

### `func_02027eb8` (Full Body with Outer/Sub)

**Call**: `func_02027eb8(r0=Sub, r1=Outer)` where `Sub = Outer + 0x18`

```46101:46146:decompiled/arm9/asm/main_5.s
func_02027eb8: ; 0x02027eb8
    stmdb sp!, {r4, r5, r6, lr}
    ldr r1, [r1, #0x4]              ; r1 = [Outer + 0x4] ← THE MYSTERIOUS POINTER!
    mov r6, r0                       ; r6 = Sub
    ldrb r0, [r1, #0x0]             ; r0 = [[Outer+0x4] + 0x0] (byte 0)
    ands r4, r0, #0x40
    movne r2, #0x1
    moveq r2, #0x0
    strb r2, [r6, #0x6b]            ; [Sub + 0x6B] = [Outer + 0x83]
    tst r0, #0x20
    movne r2, #0x1
    moveq r2, #0x0
    ands r5, r0, #0x80
    movne r0, #0x1
    strb r2, [r6, #0x6a]            ; [Sub + 0x6A] = [Outer + 0x82] (flag for -0x10 bias)
    moveq r0, #0x0
    strb r0, [r6, #0x6c]            ; [Sub + 0x6C] = [Outer + 0x84]
    ldrb r2, [r1, #0x1]             ; r2 = [[Outer+0x4] + 0x1] (byte 1)
    add r0, r1, #0x2                ; r0 = [Outer+0x4] + 2 (pointer to byte 2+)
    add r1, r6, #0x60               ; r1 = Sub + 0x60 = Outer + 0x78
    mov r2, r2, lsl #0x4
    strh r2, [r6, #0x68]            ; [Sub + 0x68] = [Outer + 0x80] (bitmask)
    ldrh r2, [r6, #0x68]
    orr r2, r2, #0x4000
    strh r2, [r6, #0x68]
    bl func_020266b4                ; Reads variable-length value from r0, stores to r1
    ; func_020266b4([Outer+0x4]+2, Sub+0x60) → [Sub+0x60] = [Outer+0x78]
    cmp r4, #0x0
    beq .L_02027f2c
    add r1, r6, #0x64               ; r1 = Sub + 0x64 = Outer + 0x7C
    bl func_020266b4                ; Also reads to [Sub+0x64]
.L_02027f2c:
    cmp r4, #0x0
    beq .L_02027f4c
    cmp r5, #0x0
    ldrne r0, [r6, #0x38]           ; r0 = [Sub + 0x38] = [Outer + 0x50]
    strne r0, [r6, #0x18]           ; [Sub + 0x18] = [Outer + 0x30]
    ldreq r0, [r6, #0x48]           ; r0 = [Sub + 0x48] = [Outer + 0x60]
    streq r0, [r6, #0x18]           ; [Sub + 0x18] = [Outer + 0x30]
    ldmia sp!, {r4, r5, r6, pc}
.L_02027f4c:
    ldr r0, [r6, #0x14]             ; r0 = [Sub + 0x14] = [Outer + 0x2C]
    str r0, [r6, #0x18]             ; [Sub + 0x18] = [Outer + 0x30]
    ldmia sp!, {r4, r5, r6, pc}
```

**Critical Line**: `ldr r1, [r1, #0x4]` loads `[Outer + 0x4]` - **THIS IS WHAT WE NEED TO FIND!**

---

## 🔍 Finding `[Outer + 0x4]` Assignment

### Object Creation Path

```
func_02069ffc
  → func_0206a948 (allocates 0x7c bytes, initializes Outer)
    → func_020676d8 (initializes Outer fields)
  → func_0206aa3c (processes Outer)
    → func_02068140 (modifies [Outer+0x4] bits)
```

### `func_020676d8` Analysis

```125003:125039:decompiled/arm9/asm/main_5.s
func_020676d8: ; 0x020676d8
    stmdb sp!, {r4, lr}
    ldr r2, .L_02067758
    mov r4, r0                      ; r4 = Outer
    str r2, [r4, #0x0]             ; [Outer + 0x0] = vtable pointer
    ldr r2, [r4, #0x4]             ; r2 = [Outer + 0x4] ← READS existing value!
    and r0, r1, #0xff
    bic r1, r2, #0xff
    orr r1, r1, r0
    bic r0, r1, #0xff00
    bic r1, r0, #0xff0000
    str r1, [r4, #0x4]             ; [Outer + 0x4] = modified bits ← MODIFIES, doesn't set pointer!
    ; ... more initialization ...
```

**Key Finding**: `func_020676d8` **reads** `[Outer+0x4]` before modifying it, so it must be set earlier!

### `func_02068140` Analysis

```125771:125796:decompiled/arm9/asm/main_5.s
func_02068140: ; 0x02068140
    stmdb sp!, {r3, lr}
    mov r1, r1, lsl #0x18
    ldr ip, [r0, #0x4]             ; ip = [Outer + 0x4] ← READS existing value!
    mov r1, r1, asr #0x18
    bic ip, ip, #0xff0000
    mov r1, r1, lsl #0x18
    orr ip, ip, r1, lsr #0x8
    mov r1, r2, lsl #0x18
    bic r2, ip, #0xff000000
    mov r1, r1, asr #0x18
    orr r1, r2, r1, lsl #0x18
    str r1, [r0, #0x4]             ; [Outer + 0x4] = modified bits ← MODIFIES, doesn't set pointer!
    ldr r2, [r3, #0x0]
    ldr r1, [sp, #0x8]
    str r2, [r0, #0x18]            ; [Outer + 0x18] = [r3+0x0]
    ldr r2, [r3, #0x4]
    str r2, [r0, #0x1c]            ; [Outer + 0x1C] = [r3+0x4]
    ldr r2, [r3, #0x8]
    str r2, [r0, #0x20]            ; [Outer + 0x20] = [r3+0x8]
    ; ...
```

**Key Finding**: `func_02068140` also **reads** `[Outer+0x4]` before modifying it, and sets `[Outer+0x18]`, `[Outer+0x1C]`, `[Outer+0x20]` from `[r3]`!

**Question**: Does `[r3]` contain the pointer that should go into `[Outer+0x4]`?

---

## 🎯 Next Steps

1. **Check if `func_020290c0` (malloc) zeroes memory** - if so, `[Outer+0x4]` starts as 0
2. **Find where `[Outer+0x4]` is initially set** - must be before `func_020676d8` reads it
3. **Check `func_0206aa3c` call to `func_02068140`** - what is `r3` parameter?
4. **Search for writes to `[Outer+0x4]` in object creation path**

---

**Status**: Re-annotated with Outer/Sub bases - now searching for `[Outer+0x4]` assignment



