# ChatGPT: [Outer+0x4] Pointer Assignment FOUND!

**Date**: 2025-01-24  
**BREAKTHROUGH**: Found the exact function that sets `[Outer+0x4]` as pointer!  
**Function**: `func_020267a4` at line 44415

---

## 🎯 The Answer

**`func_020267a4` sets `[Outer+0x4]` as pointer!**

**Line 44415**: `str r1, [r9, #0x4]` where `r9 = Outer` object!

---

## 1️⃣ Complete Xref Lists

### All Call Sites of `func_02027eb8` (3 total)

#### Call Site 1: `func_020268c8` (Line 44493)
```44468:44493:decompiled/arm9/asm/main_5.s
func_020268c8: ; 0x020268c8
    mov r4, r0                      ; r4 = Outer object
    ...
    mov r1, r4                      ; r1 = Outer
    bl func_020267a4                ; func_020267a4(r0=[Outer+0x10], r1=Outer) ← SETS POINTER!
    ldr r0, [r4, #0x4]              ; Check [Outer+0x4] != NULL
    cmp r0, #0x0
    ...
    mov r1, r4                      ; r1 = Outer
    add r0, r4, #0x18               ; r0 = Sub (Outer+0x18)
    bl func_02027eb8                ; func_02027eb8(r0=Sub, r1=Outer)
```
**Pattern**: **Pattern O (Outer object)** - `r1` is heap Outer object  
**Pointer Source**: `func_020267a4` sets `[Outer+0x4]` before call

#### Call Site 2: `func_02026c50` (Line 44746)
```44724:44746:decompiled/arm9/asm/main_5.s
func_02026c50: ; 0x02026c50
    mov r8, r1                      ; r8 = Outer object
    ...
    mov r1, r8                      ; r1 = Outer
    bl func_020267a4                ; func_020267a4(r0=[Outer+0x10], r1=Outer) ← SETS POINTER!
    ldr r0, [r8, #0x4]              ; Check [Outer+0x4] != NULL
    cmp r0, #0x0
    ...
    mov r0, r9
    mov r1, r8                      ; r1 = Outer
    bl func_02027eb8                ; func_02027eb8(r0=r9, r1=Outer)
```
**Pattern**: **Pattern O (Outer object)** - `r1` is heap Outer object  
**Pointer Source**: `func_020267a4` sets `[Outer+0x4]` before call

#### Call Site 3: `func_02027970` (Line 45679)
```45663:45679:decompiled/arm9/asm/main_5.s
func_02027970: ; 0x02027970
    mov r5, r0                      ; r5 = stack struct
    ldr r0, [r5, #0x10]
    add r1, sp, #0x10
    bl func_020267a4                ; func_020267a4(r0=[stack+0x10], r1=sp+0x10) ← SETS POINTER!
    ldr r0, [sp, #0x14]             ; Check resolved pointer
    ...
    add r1, sp, #0x10               ; r1 = sp+0x10 (stack struct with pointer at [sp+0x14])
    mov r0, r5
    bl func_02027eb8                ; func_02027eb8(r0=stack_struct, r1=sp+0x10)
```
**Pattern**: **Pattern S (Stack context)** - `r1` points to stack struct  
**Pointer Source**: `func_020267a4` sets `[sp+0x14]` (stack struct field)

---

### All Call Sites of `func_020268c8` (2 total)

#### Call Site 1: `func_02027500` (Line 45413)
```45338:45413:decompiled/arm9/asm/main_5.s
func_02027500: ; 0x02027500
    mov r4, r0                      ; r4 = Outer object
    ...
    ldr r0, [r4, #0x4]              ; r0 = [Outer+0x4]
    str r0, [sp, #0x20]             ; [sp+0x20] = [Outer+0x4] ← COPIES to stack!
    ...
    mov r0, r5                      ; r0 = sp+0x4 (stack copy)
    bl func_020268c8                ; func_020268c8(r0=sp+0x4)
```
**Pattern**: **Stack copy** - Outer object copied to stack, stack copy passed  
**Note**: `[sp+0x20]` contains copy of `[Outer+0x4]` at time of copy

#### Call Site 2: `func_02027738` (Line 45627)
```45505:45627:decompiled/arm9/asm/main_5.s
func_02027738: ; 0x02027738
    mov r6, r0                      ; r6 = Outer object
    ...
    ldr r0, [r6, #0x4]              ; r0 = [Outer+0x4]
    str r0, [sp, #0x38]             ; [sp+0x38] = [Outer+0x4] ← COPIES to stack!
    ...
    add r0, sp, #0x1c               ; r0 = sp+0x1c (stack copy)
    bl func_020268c8                ; func_020268c8(r0=sp+0x1c)
```
**Pattern**: **Stack copy** - Outer object copied to stack, stack copy passed  
**Note**: `[sp+0x38]` contains copy of `[Outer+0x4]` at time of copy

---

### All Call Sites of `func_02026c50` (2 total)

#### Call Site 1: `func_020276d8` (Line 45483)
```45474:45483:decompiled/arm9/asm/main_5.s
func_020276d8: ; 0x020276d8
    mov r7, r0                      ; r7 = Outer object
    mov r6, r1
    ...
    bl func_02026c50                ; func_02026c50(r0=Outer, r1=r6, r2=r4)
```
**Pattern**: **Pattern O (Outer object)** - `r0` is Outer object

#### Call Site 2: `func_02027970` (Line 45714)
```45692:45714:decompiled/arm9/asm/main_5.s
func_02027970: ; 0x02027970
    ...
    mov r0, r5                      ; r0 = stack struct
    mov r2, r4
    bl func_02026c50                ; func_02026c50(r0=stack_struct, r1=sp+0x10, r2=r4)
```
**Pattern**: **Pattern S (Stack context)** - Uses stack structs

---

## 2️⃣ The Critical Function: `func_020267a4`

### Full Function Body

```44385:44452:decompiled/arm9/asm/main_5.s
func_020267a4: ; 0x020267a4
    stmdb sp!, {r4, r5, r6, r7, r8, r9, lr}
    sub sp, sp, #0xc
    mov r4, r0                      ; r4 = [Outer+0x10] (search key)
    mov r9, r1                      ; r9 = Outer object (destination)
    mov r2, #0x0
    str r2, [r9, #0x4]              ; [Outer+0x4] = 0 ← INITIALIZES TO 0
    mov r0, r9
    mov r1, r4
    str r2, [r9, #0x8]              ; [Outer+0x8] = 0
    bl func_02027f58                ; Prepares search parameters
    cmp r0, #0x0
    addeq sp, sp, #0xc
    ldmeqia sp!, {r4, r5, r6, r7, r8, r9, pc}
    ldr r0, [r9, #0xc]              ; r0 = [Outer+0xC] (range start)
    ldr r1, [r9, #0x10]             ; r1 = [Outer+0x10] (range end)
    ldr r3, .L_020268a8
    sub r5, r1, r0                  ; r5 = range size
    smull r2, r1, r3, r5
    mov r3, r5, lsr #0x1f
    mov r2, r4                      ; r2 = search key ([Outer+0x10])
    add r1, r3, r1, asr #0x1        ; r1 = binary search midpoint
    bl func_02026740                ; func_02026740(r0=table_base, r1=midpoint, r2=key) ← BINARY SEARCH!
    cmp r0, #0x0
    addeq sp, sp, #0xc
    ldmeqia sp!, {r4, r5, r6, r7, r8, r9, pc}
    ldr r1, [r0, #0x4]              ; r1 = [found_entry+0x4] (flags)
    tst r1, #0x1                    ; Check bit 0
    addne r1, r0, #0x8              ; If set, r1 = found_entry+0x8 (inline pointer)
    ldreq r1, [r0, #0x8]            ; If clear, r1 = [found_entry+0x8] (pointer field)
    str r1, [r9, #0x4]              ; [Outer+0x4] = pointer ← **SETS POINTER!**
    ldr r1, [r0, #0x0]              ; r1 = [found_entry+0x0] (vtable pointer)
    str r1, [r9, #0x0]              ; [Outer+0x0] = vtable pointer
    ...
```

### What It Does

1. **Initializes**: Sets `[Outer+0x4] = 0`, `[Outer+0x8] = 0`
2. **Prepares search**: Calls `func_02027f58` to set up search parameters
3. **Binary search**: Calls `func_02026740` to find entry in table
   - Search key: `[Outer+0x10]`
   - Search range: `[Outer+0xC]` to `[Outer+0x10]`
4. **Resolves pointer**: Loads pointer from found entry
   - If `[entry+0x4]` bit 0 is set: pointer is at `entry+0x8` (inline)
   - If `[entry+0x4]` bit 0 is clear: pointer is at `[entry+0x8]` (field)
5. **Stores pointer**: **Line 44415**: `str r1, [r9, #0x4]` = `str r1, [Outer, #0x4]` ← **SETS POINTER!**
6. **Stores vtable**: `[Outer+0x0] = [found_entry+0x0]`

---

## 3️⃣ Complete Call Chain

### Object Creation (Flags Word Phase)
```
func_02069ffc (parse SEQ entry)
  → func_0206a948 (allocate Outer object, 0x7c bytes)
    → func_020676d8 (initialize Outer)
      → Sets [Outer+0x4] bits (flags word)
  → func_0206aa3c (process Outer)
    → func_02068140 (modifies [Outer+0x4] bits)
    → func_0206ac74 (uses [Outer+0x4] bits)
    → func_020678c4 (cleanup)
  → Object stored in table at [r5, #0x70]
```

### Object Activation (Pointer Phase)
```
func_020268c8 (or func_02026c50)
  → func_020267a4(r0=[Outer+0x10], r1=Outer)
    → func_02027f58 (prepare search)
    → func_02026740 (binary search in table)
    → str r1, [Outer, #0x4] ← **PHASE TRANSITION!**
  → Check [Outer+0x4] != NULL
  → func_02027eb8 (dereferences [Outer+0x4])
```

---

## 4️⃣ What Table is Searched?

**`func_02026740`** performs binary search:
- `r0` = table base (from `func_02027f58`)
- `r2` = search key (`[Outer+0x10]`)
- Returns pointer to matching entry

**The table entry structure**:
- `[entry+0x0]` = vtable pointer (stored to `[Outer+0x0]`)
- `[entry+0x4]` = flags (bit 0 determines pointer source)
- `[entry+0x8]` = pointer (stored to `[Outer+0x4]`)

**Need to find**: What table is passed to `func_02026740`? Where does it come from?

---

## 5️⃣ Pattern Classification

### Pattern O (Outer Object) - 2 call sites
- `func_020268c8` → `func_02027eb8`
- `func_02026c50` → `func_02027eb8`
- **Pointer Source**: `func_020267a4` sets `[Outer+0x4]` before call

### Pattern S (Stack Context) - 1 call site
- `func_02027970` → `func_02027eb8`
- **Pointer Source**: `func_020267a4` sets `[sp+0x14]` (stack struct field)

---

## 6️⃣ Key Questions Remaining

1. **What table is searched by `func_02026740`?**
   - Where does the table base come from?
   - What is the table structure?
   - How does `[Outer+0x10]` map to a table entry?

2. **What is `[Outer+0x10]`?**
   - This is the search key used in binary search
   - Where does it come from?
   - Is it set during object creation or later?

3. **What is the relationship between the table and SEQ data?**
   - Does the table contain pointers to SEQ data?
   - Is the table built from SEQ file?
   - How does `payload[8]` relate to the table?

---

**Status**: **BREAKTHROUGH** - Found that `func_020267a4` sets `[Outer+0x4]` as pointer via binary search in a table!



