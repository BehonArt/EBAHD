# ChatGPT: Call Sites of func_02027970 - Finding [Outer+0x4] Pointer Assignment

**Date**: 2025-01-24  
**Critical Insight**: By the time `func_02027970` is entered, `[Outer+0x4]` must already be a valid pointer  
**Goal**: Find all callers of `func_02027970` and trace where Outer objects come from

---

## 🎯 Executive Summary

**Call Sites Found**: 1 direct caller  
**Key Finding**: The caller passes a **stack struct**, not an Outer object  
**Critical Insight**: `func_02027970` calls `func_02027eb8` immediately, which dereferences `[[Outer+0x4]+0]`  
**Conclusion**: Phase transition happens BEFORE `func_02027970` is called

---

## 1️⃣ Call Site: `func_02027fd8` (Line 46216)

### Full Function Body

```46196:46217:decompiled/arm9/asm/main_5.s
func_02027fd8: ; 0x02027fd8
    mov ip, sp
    sub sp, sp, #0x70                ; Allocate 0x70 bytes on stack
    str r4, [sp, #0x2c]              ; Save registers
    str r5, [sp, #0x30]
    str r6, [sp, #0x34]
    str r7, [sp, #0x38]
    str r8, [sp, #0x3c]
    str r9, [sp, #0x40]
    str r10, [sp, #0x44]
    str r11, [sp, #0x48]
    str ip, [sp, #0x14]              ; [sp+0x14] = old sp
    str ip, [sp, #0x5c]              ; [sp+0x5c] = old sp
    str lr, [sp, #0x10]              ; [sp+0x10] = return address
    mov ip, #0x0
    str ip, [sp, #0x0]               ; [sp+0x0] = 0
    str ip, [sp, #0x4]               ; [sp+0x4] = 0 ← INITIALIZES TO 0!
    str ip, [sp, #0x8]               ; [sp+0x8] = 0
    mov r0, sp                       ; r0 = sp (pointer to stack struct)
    b func_02027970                 ; func_02027970(r0=sp) ← CALLS WITH STACK STRUCT!
```

### Key Observations

1. **Creates stack struct**: Allocates 0x70 bytes on stack
2. **Initializes `[sp+0x4] = 0`**: Sets the field to 0 (not a pointer!)
3. **Passes stack struct to `func_02027970`**: `r0 = sp` (pointer to stack struct)

### Critical Question

**If `func_02027970` receives a stack struct with `[sp+0x4] = 0`, how does `func_02027eb8` dereference it?**

**Answer**: Either:
- `func_02027970` sets `[sp+0x4]` as pointer before calling `func_02027eb8`, OR
- `func_02027eb8` handles NULL case (but we know it dereferences, so this is unlikely)

**Let me check `func_02027970` again**:

```45663:45679:decompiled/arm9/asm/main_5.s
func_02027970: ; 0x02027970
    stmdb sp!, {r3, r4, r5, lr}
    sub sp, sp, #0x28
    mov r5, r0                      ; r5 = stack struct (from func_02027fd8)
    ldr r0, [r5, #0x10]             ; r0 = [stack_struct+0x10] = lr (return address)
    add r1, sp, #0x10
    bl func_020267a4                ; Resolves pointer, stores to [sp+0x14]
    ldr r0, [sp, #0x14]             ; r0 = resolved pointer
    cmp r0, #0x0
    bne .L_02027998
    bl func_02027c74
.L_02027998:
    add r1, sp, #0x10
    mov r0, r5                      ; r0 = stack struct
    bl func_02027eb8                ; func_02027eb8(r0=stack_struct, r1=sp+0x10)
```

**Wait!** `func_02027eb8` is called with `r0 = r5` (stack struct) and `r1 = sp+0x10` (different stack struct).

**But `func_02027eb8` expects**:
- `r0 = Sub (Outer+0x18)`
- `r1 = Outer`

**This doesn't match!** Let me check the calling convention again...

Actually, looking at `func_02027eb8`:
```46103:46107:decompiled/arm9/asm/main_5.s
func_02027eb8: ; 0x02027eb8
    stmdb sp!, {r4, r5, r6, lr}
    ldr r1, [r1, #0x4]              ; r1 = [r1+0x4] ← Loads from r1 parameter!
    mov r6, r0                      ; r6 = r0 parameter
    ldrb r0, [r1, #0x0]             ; r0 = [[r1+0x4]+0] ← Dereferences!
```

So `func_02027eb8`:
- Uses `r1` parameter to load `[r1+0x4]` (the pointer)
- Uses `r0` parameter as Sub object

**In `func_02027970` call**:
- `r0 = r5` (stack struct)
- `r1 = sp+0x10` (different stack struct)

**So `func_02027eb8` would load `[sp+0x14]`** (which is set by `func_020267a4` to a resolved pointer!)

**This means**: The stack struct path uses a DIFFERENT mechanism - `func_020267a4` resolves a pointer and stores it to `[sp+0x14]`, which `func_02027eb8` then uses.

**But this is NOT the Outer object path we're tracking!**

---

## 2️⃣ The Real Question: Where Are Outer Objects (from `func_0206a948`) Used?

**Outer objects are created and stored in a table**:

```106030:106057:decompiled/arm9/asm/main_5.s
func_02057d3c: ; 0x02057d3c (loop that creates objects)
    mov r0, r10
    mov r1, r9
    bl func_02069ffc                ; Creates Outer object via func_0206a948
    cmp r7, #0x0
    beq .L_02057d68
    cmp r0, #0x0
    beq .L_02057d98
    ldr r1, [r0, #0x0]              ; r1 = vtable pointer
    ldr r1, [r1, #0x4]              ; r1 = vtable[1] function
    blx r1                          ; Call vtable function
    b .L_02057d98
.L_02057d68:
    cmp r8, #0x0
    beq .L_02057d88
    ldr r2, [r5, #0x70]             ; r2 = table base
    sub r1, r8, #0x1                ; r1 = index (r8-1)
    ldr r1, [r2, r1, lsl #0x2]      ; r1 = table[r8-1] (previous object)
    str r1, [r0, #0xc]              ; [new_object+0xC] = previous object ← LINKS OBJECTS!
    cmp r1, #0x0
    strne r0, [r1, #0x10]           ; [previous_object+0x10] = new object ← BACK LINK!
.L_02057d88:
    str r0, [sp, #0x4]
    mov r1, r6
    add r0, r5, #0x70
    bl func_020586e8                ; func_020586e8(r0=table_base, r1=?, r2=new_object)
.L_02057d98:
    ...
```

**Key Observations**:
1. Objects are created by `func_02069ffc` → `func_0206a948`
2. Objects are linked: `[new_object+0xC] = previous_object`
3. Objects are stored in table via `func_020586e8`
4. **No assignment of pointer to `[Outer+0x4]` here!**

---

## 3️⃣ Analysis of `func_020267a4` (Called by `func_02027970`)

### Full Function Body

```44385:44452:decompiled/arm9/asm/main_5.s
func_020267a4: ; 0x020267a4
    stmdb sp!, {r4, r5, r6, r7, r8, r9, lr}
    sub sp, sp, #0xc
    mov r4, r0                      ; r4 = [Outer+0x10] (from func_02027970)
    mov r9, r1                      ; r9 = sp+0x10 (stack struct pointer)
    mov r2, #0x0
    str r2, [r9, #0x4]              ; [sp+0x14] = 0
    mov r0, r9
    mov r1, r4
    str r2, [r9, #0x8]              ; [sp+0x18] = 0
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
    str r1, [r9, #0x4]              ; [sp+0x14] = pointer ← WRITES POINTER TO STACK STRUCT!
    ldr r1, [r0, #0x0]              ; r1 = [found_entry+0x0]
    str r1, [r9, #0x0]              ; [sp+0x10] = [found_entry+0x0]
    ...
    ldr r1, [r9, #0x4]              ; r1 = pointer (from line 44415)
    ldr r0, [sp, #0x0]              ; r0 = offset (from variable-length read)
    add r0, r1, r0                  ; r0 = pointer + offset
    str r0, [r9, #0x8]              ; [sp+0x18] = pointer + offset
    ...
```

**Key Observations**:
1. **`func_020267a4` does NOT write to `[Outer+0x4]`**:
   - `r9` is the stack struct pointer (`sp+0x10`), NOT the Outer object
   - All writes are to `[r9, #0x4]` = `[sp+0x14]` (stack struct field)
   - **No writes to `[r5, #0x4]` where `r5` would be Outer**

2. **`func_020267a4` resolves a pointer from a table**:
   - Line 44407: Calls `func_02026740` (binary search)
   - Line 44411-44415: Loads pointer from found entry
   - Line 44415: **Stores pointer to `[sp+0x14]`** (stack struct, not Outer)

**Conclusion**: `func_020267a4` does NOT set `[Outer+0x4]` as pointer. It sets a pointer in a stack struct.

---

## 4️⃣ The Real Outer Object Path

**Outer objects (from `func_0206a948`) are used by**:
- `func_020268c8` (checks `[Outer+0x4] != NULL`, then calls `func_02027eb8`)
- `func_02026c50` (similar pattern)

**These functions receive Outer objects, but we haven't found where they come from yet.**

**Need to find**: Who calls `func_020268c8` and `func_02026c50` with Outer objects, and where do those Outer objects come from?

---

## 5️⃣ Call Sites Summary

### Direct Call Sites of `func_02027970`

1. **`func_02027fd8`** (line 46216):
   - Creates stack struct (0x70 bytes)
   - Initializes `[sp+0x4] = 0`
   - Passes stack struct to `func_02027970`
   - **This is NOT the Outer object path we're tracking**

### Call Sites of `func_02027fd8`

1. **`func_02027b50`** (line 45852):
   - Calls `func_02027fd8` with no parameters
   - **This is a different code path (exception handling?)**

---

## 6️⃣ Next Steps

1. **Find callers of `func_020268c8` and `func_02026c50`**:
   - These are the functions that use Outer objects (from `func_0206a948`)
   - Trace where those Outer objects come from

2. **Search for direct pointer assignment**:
   - Look for `str rX, [rY, #0x4]` where `rY` is Outer object
   - Check for bulk copy operations that overwrite Outer header

3. **Check if `[Outer+0x4]` is set from `[Outer+0x40]`**:
   - `[Outer+0x40]` contains data copied from stream
   - Maybe `[Outer+0x4]` is set to point to `[Outer+0x40]` after buffer is filled?

---

**Status**: Found call site of `func_02027970`, but it uses a different object type (stack struct). Need to find where Outer objects (from table) get `[Outer+0x4]` set as pointer.



