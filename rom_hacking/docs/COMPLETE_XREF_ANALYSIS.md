# Complete Xref Analysis: func_02027eb8, func_020268c8, func_02026c50

**Date**: 2025-01-24  
**Goal**: Find ALL call sites and classify argument patterns to locate `[Outer+0x4]` pointer assignment  
**Status**: Comprehensive analysis

---

## 🎯 Executive Summary

**Call Sites Found**:
- `func_02027eb8`: 3 call sites
- `func_020268c8`: 2 call sites  
- `func_02026c50`: 2 call sites

**Pattern Classification**: Need to analyze each call site to determine argument types and sources

---

## 1️⃣ All Call Sites of `func_02027eb8`

### Call Site 1: `func_020268c8` (Line 44493)

**Context** (20 lines before call):
```44468:44493:decompiled/arm9/asm/main_5.s
func_020268c8: ; 0x020268c8
    stmdb sp!, {r3, r4, r5, lr}
    sub sp, sp, #0xa0
    mov r4, r0                      ; r4 = Outer object (from parameter r0)
.L_020268d4:
    ldr r2, [r4, #0x8]              ; r2 = [Outer+0x8]
    cmp r2, #0x0
    beq .L_020268ec
    ldrb r0, [r2, #0x0]
    tst r0, #0x80
    beq .L_02026930
.L_020268ec:
    mov r1, r4
    add r0, r4, #0x18               ; r0 = Sub (Outer+0x18)
    bl func_02027e5c                ; func_02027e5c(r0=Sub, r1=Outer)
    mov r1, r4
    bl func_020267a4                ; func_020267a4(r0=[Outer+0x10], r1=?) ← RESOLVES POINTER!
    ldr r0, [r4, #0x4]              ; r0 = [Outer+0x4] ← CHECKS IF NULL!
    cmp r0, #0x0
    addeq sp, sp, #0xa0
    moveq r0, #0xff
    ldmeqia sp!, {r3, r4, r5, pc}   ; Return if NULL
    mov r1, r4                      ; r1 = Outer
    add r0, r4, #0x18               ; r0 = Sub (Outer+0x18)
    bl func_02027eb8                ; func_02027eb8(r0=Sub, r1=Outer) ← CALL SITE 1
```

**Argument Analysis**:
- `r0 = Sub` (Outer+0x18)
- `r1 = Outer` (heap object from parameter)
- **Before call**: `func_020267a4` is called with `r1=r4` (Outer) - this might set `[Outer+0x4]`!
- **Check**: `[Outer+0x4] != NULL` before calling `func_02027eb8`

**Pattern**: **Pattern O (Outer object)** - `r1` is heap Outer object

**Key Finding**: `func_020267a4` is called BEFORE checking `[Outer+0x4]`! This might be where the pointer is set!

---

### Call Site 2: `func_02026c50` (Line 44746)

**Context** (20 lines before call):
```44724:44746:decompiled/arm9/asm/main_5.s
func_02026c50: ; 0x02026c50
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0xa4
    mov r9, r0                      ; r9 = ? (first parameter)
    mov r8, r1                      ; r8 = Outer object (from parameter r1)
    str r2, [sp, #0x0]
.L_02026c64:
    ldr r2, [r8, #0x8]              ; r2 = [Outer+0x8]
    cmp r2, #0x0
    bne .L_02026cac
    mov r0, r9
    mov r1, r8                      ; r1 = Outer
    bl func_02027e5c                ; func_02027e5c(r0=r9, r1=Outer)
    mov r1, r8                      ; r1 = Outer
    bl func_020267a4                ; func_020267a4(r0=[Outer+0x10], r1=Outer) ← RESOLVES POINTER!
    ldr r0, [r8, #0x4]              ; r0 = [Outer+0x4] ← CHECKS IF NULL!
    cmp r0, #0x0
    bne .L_02026c94
    bl func_02027c74
.L_02026c94:
    mov r0, r9                      ; r0 = ? (first parameter)
    mov r1, r8                      ; r1 = Outer
    bl func_02027eb8                ; func_02027eb8(r0=r9, r1=Outer) ← CALL SITE 2
```

**Argument Analysis**:
- `r0 = r9` (first parameter - unknown type)
- `r1 = r8` (Outer object from parameter)
- **Before call**: `func_020267a4` is called with `r1=r8` (Outer) - this might set `[Outer+0x4]`!
- **Check**: `[Outer+0x4] != NULL` before calling `func_02027eb8`

**Pattern**: **Pattern O (Outer object)** - `r1` is heap Outer object

**Key Finding**: Same pattern as Call Site 1 - `func_020267a4` is called before checking `[Outer+0x4]`!

---

### Call Site 3: `func_02027970` (Line 45679)

**Context** (20 lines before call):
```45663:45679:decompiled/arm9/asm/main_5.s
func_02027970: ; 0x02027970
    stmdb sp!, {r3, r4, r5, lr}
    sub sp, sp, #0x28
    mov r5, r0                      ; r5 = stack struct (from func_02027fd8)
    ldr r0, [r5, #0x10]             ; r0 = [stack_struct+0x10]
    add r1, sp, #0x10               ; r1 = sp+0x10 (new stack struct)
    bl func_020267a4                ; func_020267a4(r0=[stack_struct+0x10], r1=sp+0x10) ← RESOLVES POINTER!
    ldr r0, [sp, #0x14]             ; r0 = [sp+0x14] (resolved pointer)
    cmp r0, #0x0
    bne .L_02027998
    bl func_02027c74
.L_02027998:
    add r1, sp, #0x10               ; r1 = sp+0x10 (stack struct with pointer at [sp+0x14])
    mov r0, r5                      ; r0 = stack struct (from func_02027fd8)
    bl func_02027eb8                ; func_02027eb8(r0=stack_struct, r1=sp+0x10) ← CALL SITE 3
```

**Argument Analysis**:
- `r0 = r5` (stack struct from `func_02027fd8`)
- `r1 = sp+0x10` (stack struct created in `func_02027970`)
- **Before call**: `func_020267a4` is called and stores pointer to `[sp+0x14]`
- **`func_02027eb8` will load**: `[sp+0x14]` (the pointer resolved by `func_020267a4`)

**Pattern**: **Pattern S (Stack context)** - `r1` points to stack struct, pointer set by `func_020267a4`

**Key Finding**: This is the stack struct path - `func_020267a4` sets `[sp+0x14]` as pointer, which `func_02027eb8` uses.

---

## 2️⃣ All Call Sites of `func_020268c8`

### Call Site 1: `func_02027500` (Line 45413)

**Context** (30 lines before call):
```45338:45413:decompiled/arm9/asm/main_5.s
func_02027500: ; 0x02027500
    stmdb sp!, {r4, r5, lr}
    sub sp, sp, #0x8c
    ldr r2, [r1, #0x0]              ; r2 = [r1+0x0] (from parameter r1)
    mov r4, r0                      ; r4 = Outer object (from parameter r0)
    str r2, [sp, #0x4]
    ldr r0, [r1, #0x4]
    add ip, sp, #0x38
    str r0, [sp, #0x8]
    ldr r0, [r1, #0x8]
    add lr, r4, #0x1c
    str r0, [sp, #0xc]
    ldr r0, [r1, #0xc]
    mov r5, #0x5
    str r0, [sp, #0x10]
    ldr r0, [r1, #0x10]
    str r0, [sp, #0x14]
    ldr r0, [r1, #0x14]
    str r0, [sp, #0x18]
    ldr r0, [r4, #0x0]              ; r0 = [Outer+0x0]
    str r0, [sp, #0x1c]             ; [sp+0x1c] = [Outer+0x0]
    ldr r0, [r4, #0x4]              ; r0 = [Outer+0x4] ← READS from Outer!
    str r0, [sp, #0x20]             ; [sp+0x20] = [Outer+0x4] ← COPIES to stack!
    ldr r0, [r4, #0x8]
    str r0, [sp, #0x24]
    ldr r0, [r4, #0xc]
    str r0, [sp, #0x28]
    ldr r0, [r4, #0x10]
    str r0, [sp, #0x2c]
    ldr r0, [r4, #0x14]
    str r0, [sp, #0x30]
    ldr r0, [r4, #0x18]
    str r0, [sp, #0x34]
.L_02027580:
    ldmia lr!, {r0, r1, r2, r3}     ; Bulk copy from Outer+0x1C
    stmia ip!, {r0, r1, r2, r3}
    subs r5, r5, #0x1
    bne .L_02027580
    ldr r1, [lr, #0x0]
    add r0, sp, #0x4
    str r1, [ip, #0x0]
    bl func_020268ac                ; func_020268ac(r0=sp+0x4)
    add r5, sp, #0x4                ; r5 = sp+0x4 (pointer to stack copy)
.L_020275a4:
    cmp r0, #0x12
    addls pc, pc, r0, lsl #0x2
    b .L_020275fc
.L_020275b0: ; jump table
    ...
.L_02027608:
    mov r0, r5                      ; r0 = sp+0x4 (stack copy of Outer)
    bl func_020268c8                ; func_020268c8(r0=sp+0x4) ← CALL SITE 1
```

**Argument Analysis**:
- `r0 = sp+0x4` (stack copy of Outer object)
- **Stack copy created**: Lines 45359-45377 copy Outer object to stack
- **`[sp+0x20]` contains**: Copy of `[Outer+0x4]` at time of copy
- **No modification**: Stack copy is not modified before `func_020268c8` call

**Pattern**: **Stack copy of Outer object** - Outer object is copied to stack, then stack copy is passed

**Key Finding**: `[sp+0x20]` (which becomes `[r0+0x4]` in `func_020268c8`) contains whatever `[Outer+0x4]` was when copied. **The pointer must be set BEFORE the copy!**

---

### Call Site 2: `func_02027738` (Line 45627)

**Context** (30 lines before call):
```45505:45627:decompiled/arm9/asm/main_5.s
func_02027738: ; 0x02027738
    stmdb sp!, {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #0xa4
    mov r5, r1                      ; r5 = ? (from parameter r1)
    ldr r1, [r5, #0x0]
    mov r6, r0                      ; r6 = Outer object (from parameter r0)
    str r1, [sp, #0x1c]             ; [sp+0x1c] = [r5+0x0]
    ldr r0, [r5, #0x4]
    add r8, sp, #0x50
    str r0, [sp, #0x20]             ; [sp+0x20] = [r5+0x4]
    ldr r0, [r5, #0x8]
    mov r4, r2
    str r0, [sp, #0x24]
    ldr r0, [r5, #0xc]
    add r9, r6, #0x1c
    str r0, [sp, #0x28]
    ldr r0, [r5, #0x10]
    mov r7, #0x5
    str r0, [sp, #0x2c]
    ldr r0, [r5, #0x14]
    str r0, [sp, #0x30]
    ldr r0, [r6, #0x0]              ; r0 = [Outer+0x0]
    str r0, [sp, #0x34]             ; [sp+0x34] = [Outer+0x0]
    ldr r0, [r6, #0x4]              ; r0 = [Outer+0x4] ← READS from Outer!
    str r0, [sp, #0x38]             ; [sp+0x38] = [Outer+0x4] ← COPIES to stack!
    ldr r0, [r6, #0x8]
    str r0, [sp, #0x3c]
    ldr r0, [r6, #0xc]
    str r0, [sp, #0x40]
    ldr r0, [r6, #0x10]
    str r0, [sp, #0x44]
    ldr r0, [r6, #0x14]
    str r0, [sp, #0x48]
    ldr r0, [r6, #0x18]
    str r0, [sp, #0x4c]
.L_020277c0:
    ldmia r9!, {r0, r1, r2, r3}     ; Bulk copy from Outer+0x1C
    stmia r8!, {r0, r1, r2, r3}
    subs r7, r7, #0x1
    bne .L_020277c0
    ldr r1, [r9, #0x0]
    add r0, sp, #0x1c
    str r1, [r8, #0x0]
    bl func_020268ac                ; func_020268ac(r0=sp+0x1c)
    ...
.L_020278fc:
    add r0, sp, #0x1c               ; r0 = sp+0x1c (stack copy)
    bl func_020268c8                ; func_020268c8(r0=sp+0x1c) ← CALL SITE 2
```

**Argument Analysis**:
- `r0 = sp+0x1c` (stack copy)
- **Stack copy created**: Lines 45509-45539 copy Outer object and r5 object to stack
- **`[sp+0x38]` contains**: Copy of `[Outer+0x4]` at time of copy
- **No modification**: Stack copy is not modified before `func_020268c8` call

**Pattern**: **Stack copy of Outer object** - Outer object is copied to stack, then stack copy is passed

**Key Finding**: Same as Call Site 1 - `[sp+0x38]` contains whatever `[Outer+0x4]` was when copied. **The pointer must be set BEFORE the copy!**

---

## 3️⃣ All Call Sites of `func_02026c50`

### Call Site 1: `func_020276d8` (Line 45483)

**Context** (30 lines before call):
```45474:45483:decompiled/arm9/asm/main_5.s
func_020276d8: ; 0x020276d8
    stmdb sp!, {r3, r4, r5, r6, r7, lr}
    mov r4, r3                      ; r4 = ? (from parameter r3)
    mov r5, r2                      ; r5 = ? (from parameter r2)
    mov r2, r4
    mov r7, r0                      ; r7 = Outer object (from parameter r0)
    mov r6, r1                      ; r6 = ? (from parameter r1)
    bl func_02026c50                ; func_02026c50(r0=r7, r1=r6, r2=r4) ← CALL SITE 1
```

**Argument Analysis**:
- `r0 = r7` (Outer object from parameter)
- `r1 = r6` (unknown from parameter)
- `r2 = r4` (unknown from parameter)

**Pattern**: **Pattern O (Outer object)** - `r0` is Outer object

**Need to trace**: Where does `r7` (Outer object) come from?

---

### Call Site 2: `func_02027970` (Line 45714)

**Context** (20 lines before call):
```45692:45714:decompiled/arm9/asm/main_5.s
.L_020279d4:
    add r1, sp, #0x10
    add r2, sp, #0x0
    mov r0, r5                      ; r0 = stack struct (from func_02027fd8)
    bl func_02027738                ; func_02027738(r0=stack_struct, r1=sp+0x10, r2=sp+0x0)
    mov r4, r0
    ldrb r1, [r4, #0x1]
    ldrb r0, [r4, #0x2]
    ldrb r2, [r4, #0x3]
    ldrb r3, [r4, #0x4]
    orr r0, r1, r0, lsl #0x8
    orr r0, r0, r2, lsl #0x10
    orr r2, r0, r3, lsl #0x18
    add r1, sp, #0x10
    mov r0, r5                      ; r0 = stack struct
    mov r2, r4                      ; r2 = return value from func_02027738
    bl func_02026c50                ; func_02026c50(r0=stack_struct, r1=sp+0x10, r2=r4) ← CALL SITE 2
```

**Argument Analysis**:
- `r0 = r5` (stack struct from `func_02027fd8`)
- `r1 = sp+0x10` (stack struct)
- `r2 = r4` (return value from `func_02027738`)

**Pattern**: **Pattern S (Stack context)** - Uses stack structs

---

## 4️⃣ Critical Finding: `func_020267a4` Called Before `func_02027eb8`!

**In BOTH Call Sites 1 and 2 of `func_02027eb8`**:
- `func_020267a4` is called BEFORE checking `[Outer+0x4]`
- `func_020267a4` is called with `r1 = Outer` object
- Then `[Outer+0x4]` is checked for NULL

**But `func_020267a4` writes to `[r9, #0x4]` where `r9` is the stack struct parameter, NOT the Outer object!**

**Wait - let me check the calling convention again**:

In `func_020268c8`:
```assembly
mov r1, r4                      ; r1 = Outer
bl func_020267a4                ; func_020267a4(r0=[Outer+0x10], r1=Outer)
```

In `func_020267a4`:
```assembly
mov r4, r0                      ; r4 = [Outer+0x10]
mov r9, r1                      ; r9 = Outer
...
str r1, [r9, #0x4]              ; [Outer+0x4] = pointer ← WRITES TO OUTER!
```

**YES! `func_020267a4` DOES write to `[Outer+0x4]` when called with `r1=Outer`!**

---

## 5️⃣ The Missing Link Found!

**`func_020267a4` sets `[Outer+0x4]` as pointer!**

**In `func_020268c8` and `func_02026c50`**:
1. Call `func_020267a4(r0=[Outer+0x10], r1=Outer)`
2. `func_020267a4` resolves a pointer from a table and stores it to `[Outer+0x4]` (line 44415)
3. Check if `[Outer+0x4] != NULL`
4. If non-NULL, call `func_02027eb8` which dereferences `[Outer+0x4]`

**This is the phase transition point!**

---

## 6️⃣ Critical Re-examination: Does `func_020267a4` Write to `[Outer+0x4]`?

### Full Function Body of `func_020267a4`

```44385:44452:decompiled/arm9/asm/main_5.s
func_020267a4: ; 0x020267a4
    stmdb sp!, {r4, r5, r6, r7, r8, r9, lr}
    sub sp, sp, #0xc
    mov r4, r0                      ; r4 = [Outer+0x10] (from caller)
    mov r9, r1                      ; r9 = Outer object (from caller)
    mov r2, #0x0
    str r2, [r9, #0x4]              ; [Outer+0x4] = 0 ← WRITES TO OUTER!
    mov r0, r9
    mov r1, r4
    str r2, [r9, #0x8]              ; [Outer+0x8] = 0
    bl func_02027f58
    cmp r0, #0x0
    addeq sp, sp, #0xc
    ldmeqia sp!, {r4, r5, r6, r7, r8, r9, pc}
    ldr r0, [r9, #0xc]              ; r0 = [Outer+0xC]
    ldr r1, [r9, #0x10]             ; r1 = [Outer+0x10]
    ldr r3, .L_020268a8
    sub r5, r1, r0
    smull r2, r1, r3, r5
    mov r3, r5, lsr #0x1f
    mov r2, r4
    add r1, r3, r1, asr #0x1
    bl func_02026740                ; Binary search in table
    cmp r0, #0x0
    addeq sp, sp, #0xc
    ldmeqia sp!, {r4, r5, r6, r7, r8, r9, pc}
    ldr r1, [r0, #0x4]              ; r1 = [found_entry+0x4]
    tst r1, #0x1                    ; Check bit 0
    addne r1, r0, #0x8              ; If set, r1 = found_entry+0x8
    ldreq r1, [r0, #0x8]            ; If clear, r1 = [found_entry+0x8]
    str r1, [r9, #0x4]              ; [Outer+0x4] = pointer ← WRITES TO OUTER!
    ldr r1, [r0, #0x0]              ; r1 = [found_entry+0x0]
    str r1, [r9, #0x0]              ; [Outer+0x0] = [found_entry+0x0]
    ...
```

### Key Finding

**YES! `func_020267a4` DOES write to `[Outer+0x4]`!**

**Line 44415**: `str r1, [r9, #0x4]` where `r9 = Outer` object!

**What happens**:
1. Line 44391: `str r2, [r9, #0x4]` - Sets `[Outer+0x4] = 0` initially
2. Line 44407: Calls `func_02026740` (binary search) to find entry in table
3. Line 44411-44414: Loads pointer from found entry
4. Line 44415: **`str r1, [r9, #0x4]` - Sets `[Outer+0x4] = pointer`!**

**This is the phase transition point!**

---

## 7️⃣ How `func_020267a4` Works

### Input Parameters
- `r0 = [Outer+0x10]` (some value/pointer from Outer object)
- `r1 = Outer` object pointer

### Process
1. **Initializes**: Sets `[Outer+0x4] = 0`, `[Outer+0x8] = 0`
2. **Calls `func_02027f58`**: Prepares search parameters
3. **Binary search**: Calls `func_02026740` to find entry in table
4. **Resolves pointer**: Loads pointer from found entry
5. **Stores pointer**: `[Outer+0x4] = pointer` (line 44415)
6. **Stores vtable**: `[Outer+0x0] = [found_entry+0x0]` (line 44416)

### What Table is Searched?

**`func_02026740`** performs binary search:
- `r0` = table base
- `r2` = search key (from `r4 = [Outer+0x10]`)
- Returns pointer to matching entry

**The table entry contains**:
- `[entry+0x0]` = vtable pointer (stored to `[Outer+0x0]`)
- `[entry+0x4]` = flags (bit 0 determines pointer source)
- `[entry+0x8]` = pointer (stored to `[Outer+0x4]`)

---

## 8️⃣ Complete Call Chain for Outer Objects

```
func_02069ffc (parse SEQ entry)
  → func_0206a948 (allocate Outer object)
    → func_020676d8 (initialize Outer, sets [Outer+0x4] bits)
  → func_0206aa3c (process Outer)
    → func_02068140 (modifies [Outer+0x4] bits)
  → Object stored in table

Later, when object is used:
func_020268c8 (or func_02026c50)
  → func_020267a4(r0=[Outer+0x10], r1=Outer)
    → func_02026740 (binary search in table)
    → str r1, [Outer+0x4] ← SETS POINTER!
  → Check [Outer+0x4] != NULL
  → func_02027eb8 (dereferences [Outer+0x4])
```

---

## 9️⃣ Pattern Classification Summary

### `func_02027eb8` Call Sites

| Call Site | r0 | r1 | Pattern | Pointer Source |
|-----------|----|----|---------|----------------|
| `func_020268c8` (44493) | Sub (Outer+0x18) | Outer | **Pattern O** | `func_020267a4` sets `[Outer+0x4]` |
| `func_02026c50` (44746) | ? (r9) | Outer | **Pattern O** | `func_020267a4` sets `[Outer+0x4]` |
| `func_02027970` (45679) | stack struct | sp+0x10 | **Pattern S** | `func_020267a4` sets `[sp+0x14]` |

### `func_020268c8` Call Sites

| Call Site | r0 | Pattern | Notes |
|-----------|----|---------|-------|
| `func_02027500` (45413) | sp+0x4 (stack copy) | Stack copy | Copy of Outer, `[sp+0x20]` = `[Outer+0x4]` |
| `func_02027738` (45627) | sp+0x1c (stack copy) | Stack copy | Copy of Outer, `[sp+0x38]` = `[Outer+0x4]` |

### `func_02026c50` Call Sites

| Call Site | r0 | r1 | Pattern | Notes |
|-----------|----|----|---------|-------|
| `func_020276d8` (45483) | Outer | ? | **Pattern O** | Outer object from parameter |
| `func_02027970` (45714) | stack struct | sp+0x10 | **Pattern S** | Stack struct path |

---

## 🔟 The Answer: `func_020267a4` Sets `[Outer+0x4]` as Pointer!

**In `func_020268c8` and `func_02026c50`**:
1. `func_020267a4` is called with `r1 = Outer` object
2. `func_020267a4` performs binary search to find entry in table
3. `func_020267a4` loads pointer from found entry
4. **Line 44415**: `str r1, [r9, #0x4]` = `str r1, [Outer, #0x4]` ← **SETS POINTER!**
5. Then `[Outer+0x4]` is checked for NULL
6. If non-NULL, `func_02027eb8` dereferences it

**The phase transition happens in `func_020267a4` at line 44415!**

---

**Status**: Analysis complete - `func_020267a4` is the function that sets `[Outer+0x4]` as pointer!

