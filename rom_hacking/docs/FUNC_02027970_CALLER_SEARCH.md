# Caller Search: func_02027970 - Finding [Outer+0x4] Pointer Assignment

**Date**: 2025-01-24  
**Goal**: Find all callers of `func_02027970` and trace where Outer objects come from  
**Status**: Search in progress

---

## 🎯 Critical Insight

**By the time `func_02027970` is entered, `[Outer+0x4]` must already be a valid pointer**, because:
- `func_02027970` calls `func_02027eb8` immediately (line 45679)
- `func_02027eb8` dereferences `[[Outer+0x4]+0]` (line 46105-46107)

**Therefore**: The phase transition happens BEFORE `func_02027970` is called.

---

## 1️⃣ Call Sites of `func_02027970`

### Call Site 1: `func_02027fd8` (Line 46216)

```46196:46217:decompiled/arm9/asm/main_5.s
func_02027fd8: ; 0x02027fd8
    mov ip, sp
    sub sp, sp, #0x70
    str r4, [sp, #0x2c]
    str r5, [sp, #0x30]
    str r6, [sp, #0x34]
    str r7, [sp, #0x38]
    str r8, [sp, #0x3c]
    str r9, [sp, #0x40]
    str r10, [sp, #0x44]
    str r11, [sp, #0x48]
    str ip, [sp, #0x14]
    str ip, [sp, #0x5c]
    str lr, [sp, #0x10]
    mov ip, #0x0
    str ip, [sp, #0x0]              ; [sp+0x0] = 0
    str ip, [sp, #0x4]              ; [sp+0x4] = 0
    str ip, [sp, #0x8]              ; [sp+0x8] = 0
    mov r0, sp                      ; r0 = sp (pointer to stack struct)
    b func_02027970                 ; func_02027970(r0=sp) ← CALLS WITH STACK STRUCT!
```

**Key Observations**:
1. **`func_02027fd8` creates a stack struct** (0x70 bytes)
2. **Initializes first 3 words to 0**: `[sp+0x0]`, `[sp+0x4]`, `[sp+0x8]` = 0
3. **Calls `func_02027970` with `r0 = sp`** (pointer to stack struct, NOT Outer object!)

**Critical**: `func_02027970` receives a **stack struct**, not an Outer object!

**This means**: Either:
- `func_02027970` is being used with a different object type (stack struct), OR
- The stack struct IS the Outer object (created on stack)

**Need to check**: Does `func_02027970` work with stack structs, or is there another caller that passes an Outer object?

---

## 2️⃣ Analysis of `func_020267a4` (Called by `func_02027970`)

### Full Function Body

```44385:44452:decompiled/arm9/asm/main_5.s
func_020267a4: ; 0x020267a4
    stmdb sp!, {r4, r5, r6, r7, r8, r9, lr}
    sub sp, sp, #0xc
    mov r4, r0                      ; r4 = [Outer+0x10] (from func_02027970)
    mov r9, r1                      ; r9 = sp+0x10 (stack struct pointer)
    mov r2, #0x0
    str r2, [r9, #0x4]              ; [sp+0x14] = 0 ← WRITES to stack struct!
    mov r0, r9
    mov r1, r4
    str r2, [r9, #0x8]              ; [sp+0x18] = 0 ← WRITES to stack struct!
    bl func_02027f58
    cmp r0, #0x0
    addeq sp, sp, #0xc
    ldmeqia sp!, {r4, r5, r6, r7, r8, r9, pc}
    ldr r0, [r9, #0xc]              ; r0 = [sp+0x1C]
    ldr r1, [r9, #0x10]             ; r1 = [sp+0x20]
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
    str r1, [r9, #0x4]              ; [sp+0x14] = pointer ← WRITES POINTER!
    ldr r1, [r0, #0x0]              ; r1 = [found_entry+0x0]
    str r1, [r9, #0x0]              ; [sp+0x10] = [found_entry+0x0]
    ldr r1, [r0, #0x0]              ; r1 = [found_entry+0x0]
    ldr r0, [r9, #0x4]              ; r0 = pointer (from line 44415)
    sub r7, r4, r1                  ; r7 = offset calculation
    bl func_02027f78
    mov r8, #0x0
    add r5, sp, #0x4
    add r4, sp, #0x0
    add r6, sp, #0x8
.L_02026844:
    mov r1, r6
    bl func_020266b4                ; Variable-length read
    ldr r1, [sp, #0x8]
    cmp r1, #0x0
    addeq sp, sp, #0xc
    ldmeqia sp!, {r4, r5, r6, r7, r8, r9, pc}
    mov r1, r5
    bl func_020266b4                ; Variable-length read
    mov r1, r4
    bl func_020266b4                ; Variable-length read
    ldr r1, [sp, #0x8]
    add r2, r8, r1
    cmp r7, r2
    addlo sp, sp, #0xc
    ldmloia sp!, {r4, r5, r6, r7, r8, r9, pc}
    ldr r1, [sp, #0x4]
    add r8, r2, r1
    cmp r7, r8
    bhi .L_02026844
    ldr r1, [r9, #0x4]              ; r1 = pointer (from line 44415)
    ldr r0, [sp, #0x0]              ; r0 = offset (from variable-length read)
    add r0, r1, r0                  ; r0 = pointer + offset
    str r0, [r9, #0x8]              ; [sp+0x18] = pointer + offset ← WRITES POINTER!
    add sp, sp, #0xc
    ldmia sp!, {r4, r5, r6, r7, r8, r9, pc}
```

### Key Observations

1. **`func_020267a4` does NOT write to `[Outer+0x4]`**:
   - `r9` is the stack struct pointer (`sp+0x10`), NOT the Outer object
   - All writes are to `[r9, #0x4]` = `[sp+0x14]` (stack struct field)
   - **No writes to `[r5, #0x4]` where `r5` would be Outer**

2. **`func_020267a4` resolves a pointer from a table**:
   - Line 44407: Calls `func_02026740` (binary search)
   - Line 44411-44415: Loads pointer from found entry
   - Line 44415: **Stores pointer to `[sp+0x14]`** (stack struct, not Outer)

3. **The pointer is stored in the stack struct, not Outer**:
   - `[sp+0x14]` = pointer resolved from table
   - This pointer is used later, but NOT stored to `[Outer+0x4]`

**Conclusion**: `func_020267a4` does NOT set `[Outer+0x4]` as pointer.

---

## 3️⃣ What `func_02027970` Does

```45663:45697:decompiled/arm9/asm/main_5.s
func_02027970: ; 0x02027970
    stmdb sp!, {r3, r4, r5, lr}
    sub sp, sp, #0x28
    mov r5, r0                      ; r5 = Outer object (from parameter r0)
    ldr r0, [r5, #0x10]             ; r0 = [Outer+0x10]
    add r1, sp, #0x10
    bl func_020267a4                ; Resolves pointer, stores to [sp+0x14]
    ldr r0, [sp, #0x14]             ; r0 = resolved pointer
    cmp r0, #0x0
    bne .L_02027998
    bl func_02027c74
.L_02027998:
    add r1, sp, #0x10
    mov r0, r5                      ; r0 = Outer
    bl func_02027eb8                ; func_02027eb8(r0=Outer, r1=sp+0x10) ← DEREFERENCES [Outer+0x4]!
    ...
```

**Key Point**: `func_02027eb8` is called with `r0=Outer` and `r1=sp+0x10`. Inside `func_02027eb8`:
- Line 46105: `ldr r1, [r1, #0x4]` = `ldr r1, [Outer, #0x4]` ← Loads pointer from Outer!
- Line 46107: `ldrb r0, [r1, #0x0]` ← Dereferences the pointer!

**This means `[Outer+0x4]` MUST be a valid pointer when `func_02027970` is called!**

---

## 4️⃣ Search for Direct Pointer Assignment to `[Outer+0x4]`

### Pattern to Find

A basic block that does:
- `ldr rX, [something]` / `mov rX, <ptr>` / `add rX, ...` (load pointer)
- `str rX, [rY, #0x4]` where `rY` is Outer object
- **NO** `ldr r?, [rY, #0x4]` before the `str` (no read-modify-write)

### Bulk Copy Operations

Functions that might overwrite Outer object header:
- `func_0200ba70` (memcpy)
- `func_0200b9dc` (memset/zero)
- Loops of `ldmia/stmia` copying > 0x10 bytes into Outer

---

## 5️⃣ Next Steps

1. **Find callers of `func_02027970`**:
   - Search for indirect calls (function pointers)
   - Check if called from Thumb code
   - Search for address `0x02027970` in hex

2. **Trace Outer object source**:
   - Where does the Outer object come from when `func_02027970` is called?
   - Is it loaded from a table?
   - Is it returned from a function?
   - Is it a field of another struct?

3. **Search for direct pointer assignment**:
   - Look for `str rX, [rY, #0x4]` where `rY` is Outer
   - Check for bulk copy operations that overwrite Outer header

---

## 6️⃣ Caller of `func_02027fd8`

### Call Site: `func_02027af4` (Line 45852)

```45820:45856:decompiled/arm9/asm/main_5.s
func_02027af4: ; 0x02027af4 (partial)
    stmdb sp!, {r3, r4, r5, r6, r7, r8, r11, lr}
    sub sp, sp, #0x18
    mov r11, sp
    movs r4, r3
    mov r7, r0                      ; r7 = ?
    mov r6, r1                      ; r6 = ?
    mov r5, r2                      ; r5 = ?
    ...
    ldr r3, [r11, #0x38]
    mov r0, r7
    mov r1, r8
    mov r2, r5
    bl func_02027af4                ; Recursive call?
    bl func_02027fd8                ; func_02027fd8() ← CALLS WITH NO PARAMETERS!
    add r0, r11, #0x0
    bl func_02027a5c
```

**Key Observations**:
- `func_02027fd8` is called with **NO parameters** (no `r0` set before call)
- This means `func_02027fd8` creates its own stack struct and passes it to `func_02027970`
- **This is a different code path from the Outer objects created by `func_0206a948`**

---

## 7️⃣ Critical Realization: Two Different Object Types

**There are TWO different object types being processed:**

1. **Outer Objects** (created by `func_0206a948`):
   - 0x7c bytes
   - Created in `func_02069ffc`
   - Stored in table at `[r5, #0x70]`
   - Used by `func_020268c8` and `func_02026c50`
   - **These are the ones we need to find `[Outer+0x4]` assignment for**

2. **Stack Struct Objects** (created by `func_02027fd8`):
   - 0x70 bytes on stack
   - Created in `func_02027fd8`
   - Passed to `func_02027970`
   - **Different code path, not the Outer objects we're tracking**

---

## 8️⃣ Where Are Outer Objects (from `func_0206a948`) Used?

**Outer objects are created in `func_02069ffc` and stored in a table:**

```106030:106061:decompiled/arm9/asm/main_5.s
func_02057d3c: ; 0x02057d3c (loop that calls func_02069ffc)
    ...
    bl func_02069ffc                ; Creates Outer object
    ...
    ldr r2, [r5, #0x70]             ; r2 = table base
    sub r1, r8, #0x1                ; r1 = index (r8-1)
    ldr r1, [r2, r1, lsl #0x2]      ; r1 = table[r8-1] (previous object)
    str r0, [r2, r8, lsl #0x2]      ; table[r8] = new Outer object ← STORED IN TABLE!
```

**Objects are stored in table at `[r5, #0x70]`**

**Need to find**: Where are objects loaded from this table and where is `[Outer+0x4]` set as pointer?

---

## 9️⃣ Search for Direct Pointer Assignment

### Pattern: Direct Assignment (No Read-Modify-Write)

Look for:
- `ldr rX, [something]` / `mov rX, <ptr>` / `add rX, ...` (load pointer)
- `str rX, [rY, #0x4]` where `rY` is Outer object
- **NO** `ldr r?, [rY, #0x4]` before the `str` in the same basic block

### Pattern: Bulk Copy Overwrite

Look for:
- `func_0200ba70` (memcpy) copying into Outer object starting at offset 0
- Loops of `ldmia/stmia` copying > 0x10 bytes into Outer object
- These would overwrite `[Outer+0x4]` without showing a single `str`

---

**Status**: Need to find where Outer objects (from table) get `[Outer+0x4]` set as pointer

