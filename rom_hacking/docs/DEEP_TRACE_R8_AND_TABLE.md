# Deep Trace: r8 Index Path and Table Construction

**Date**: 2025-01-20  
**Goal**: Prove exactly how `r8` (table index) is computed and where table at `r5+0x70` is built  
**Target**: Complete mapping from SEQ field → r8 → table entry → obj[0x0C] → func_0206a1f8

---

## ✅ Task A: Fully Annotate func_02057cac and func_02057d3c (r8 Origin)

### PROVEN: r8 is a Loop Counter, 0-Based, Bounded by Stream Value

**Function**: `func_02057cac` (0x02057cac)  
**Function**: `func_02057d3c` (loop at 0x02057d3c)

**r8 Initialization** (line 106026):
```106026:106026:decompiled/arm9/asm/main_5.s
    mov r8, #0x0
```

**r8 Update** (line 106059):
```106059:106059:decompiled/arm9/asm/main_5.s
    add r8, r8, #0x1
```

**r8 Loop Condition** (lines 106058-106061):
```106058:106061:decompiled/arm9/asm/main_5.s
    ldrsh r0, [sp, #0x0]
    add r8, r8, #0x1
    cmp r8, r0
    blo .L_02057d3c
```

**Loop Bound Source** (lines 106020-106022):
```106020:106022:decompiled/arm9/asm/main_5.s
    mov r0, r10
    bl func_02057728
    ldrsh r1, [sp, #0x0]
```

**func_02057728** (lines 105565-105576):
```105565:105576:decompiled/arm9/asm/main_5.s
func_02057728: ; 0x02057728
    stmdb sp!, {r4, lr}
    mov r4, r0
    ldr r0, [r4, #0xc]
    mov r2, #0x2
    bl func_0200ba70
    ldr r1, [r4, #0xc]
    mov r0, r4
    add r1, r1, #0x2
    str r1, [r4, #0xc]
    ldmia sp!, {r4, pc}
```

**What func_02057728 does**:
- Reads 2 bytes from `[r4+0xc]` (stream pointer)
- Stores to `[r1]` (stack pointer in our case)
- Advances `r4+0xc` by 2 bytes
- Returns the 16-bit value (signed halfword)

**Table Lookup** (lines 106044-106049):
```106044:106049:decompiled/arm9/asm/main_5.s
    cmp r8, #0x0
    beq .L_02057d88
    ldr r2, [r5, #0x70]
    sub r1, r8, #0x1
    ldr r1, [r2, r1, lsl #0x2]
    str r1, [r0, #0xc]
```

**Precise Statement**:
> **r8 is a loop counter, initialized to 0, incremented each iteration, range-checked against a 16-bit value read from stream (r10+0xc), and used as 1-based index (r8-1) into table at r5+0x70. The loop runs from r8=0 to r8 < (stream_value), so r8 can be 0, but table lookup only happens when r8 > 0 (skip first iteration).**

**Key Observations**:
- r8 starts at 0, increments to stream_value-1
- Table lookup uses `r8-1`, so first valid index is 0 (when r8=1)
- If r8=0, table lookup is skipped (line 106044)
- **r8 is NOT directly from SEQ payload[8] - it's a loop counter!**

---

## ✅ Task B: Find Who Builds r5+0x70 and Sets r5+0x78 (Table + Count)

### PROVEN: Table is Dynamically Allocated and Grown

**Table Structure**:
- `r5+0x70` = table base pointer (array of 32-bit pointers)
- `r5+0x78` = table count (number of entries)
- `r5+0x7c` = current table pointer (for appending)

**Table Initialization** (line 106023-106024):
```106023:106024:decompiled/arm9/asm/main_5.s
    add r0, r5, #0x70
    bl func_02058744
```

**func_02058744** (lines 106813-106839):
```106813:106839:decompiled/arm9/asm/main_5.s
func_02058744: ; 0x02058744
    stmdb sp!, {r4, r5, r6, lr}
    mov r6, r0
    ldr r0, [r6, #0x4]
    cmp r1, r0
    ldmlsia sp!, {r4, r5, r6, pc}
    mov r4, r0, lsl #0x2
    movs r5, r1, lsl #0x2
    str r1, [r6, #0x4]
    ldmeqia sp!, {r4, r5, r6, pc}
    mov r0, r5
    bl func_020290c0
    mov r2, r5
    mov r1, #0x0
    mov r5, r0
    bl func_0200b9dc
    ldr r0, [r6, #0x0]
    cmp r0, #0x0
    beq .L_020587a0
    mov r1, r5
    mov r2, r4
    bl func_0200ba70
    ldr r0, [r6, #0x0]
    bl func_020290d0
.L_020587a0:
    str r5, [r6, #0x0]
    ldmia sp!, {r4, r5, r6, pc}
```

**What func_02058744 does**:
- Takes `r0` = struct pointer (r5+0x70)
- Takes `r1` = desired count
- If current count < desired count:
  - Allocates new buffer via `func_020290c0` (malloc-like)
  - Zeroes it via `func_0200b9dc`
  - Copies old data if exists
  - Updates `[r0+0x0]` = new table base
  - Updates `[r0+0x4]` = new count

**Table Entry Appending** (line 106056):
```106056:106056:decompiled/arm9/asm/main_5.s
    bl func_020586e8
```

**func_020586e8** (lines 106783-106809):
```106783:106809:decompiled/arm9/asm/main_5.s
func_020586e8: ; 0x020586e8
    stmdb sp!, {r3, r4, r5, lr}
    mov r4, r0
    ldr r2, [r4, #0x4]
    mov r5, r1
    cmp r2, #0x0
    bne .L_02058708
    mov r1, #0x2
    bl func_02058744
.L_02058708:
    ldr r1, [r4, #0x4]
    ldr r0, [r4, #0x8]
    cmp r0, r1
    bne .L_02058724
    mov r0, r4
    mov r1, r1, lsl #0x1
    bl func_02058744
.L_02058724:
    ldr r2, [r5, #0x0]
    ldr r1, [r4, #0x0]
    ldr r0, [r4, #0x8]
    str r2, [r1, r0, lsl #0x2]
    ldr r0, [r4, #0x8]
    add r0, r0, #0x1
    str r0, [r4, #0x8]
    ldmia sp!, {r3, r4, r5, pc}
```

**What func_020586e8 does**:
- Takes `r0` = table struct (r5+0x70)
- Takes `r1` = object pointer to append
- If table is empty, allocates for 2 entries
- If table is full, doubles capacity
- Appends `[r1+0x0]` (object pointer) to table
- Increments table count

**Constructor Path**:
> **func_02058744 allocates table → func_020586e8 fills it from objects returned by func_02069ffc → stores to ctx[0x70], ctx[0x78] (count), ctx[0x7c] (current pointer)**

**Table Population**:
- Table is populated **during the loop** (line 106056)
- Each iteration calls `func_02069ffc` which returns an object
- Object is appended to table via `func_020586e8`
- **Table entries come from func_02069ffc return values, not from SEQ directly!**

---

## ⚠️ Task C: Tie r8 to SEQ Parsing (Critical Finding)

### CRITICAL: r8 is NOT payload[8]/record0[2] - It's a Loop Counter!

**Key Discovery**: The table lookup `table[r8-1]` is **NOT directly indexed by SEQ payload[8]!**

**What r8 Actually Is**:
- **Loop counter**: 0 to (stream_value - 1)
- **Stream value**: 16-bit count read from stream via `func_02057728(r10)`
- **Table index**: Uses `r8-1` to index previous object in table (for linking)

**What This Means**:
- r8 increments each loop iteration: 0, 1, 2, 3, ...
- Table is built by appending objects returned from `func_02069ffc`
- `table[r8-1]` gets the **previous object** to link to current object
- **The connection to SEQ payload[8] must be inside func_02069ffc or the objects it creates**

**func_0206a1f8 Call Analysis** (lines 128048-128058):
```128048:128058:decompiled/arm9/asm/main_5.s
    add r1, sp, #0x12
    mov r5, r0
    bl func_0206a1f8
    add r1, sp, #0x11
    bl func_0206a1f8
    add r1, sp, #0x10
    bl func_0206a1f8
    add r1, sp, #0x24
    bl func_02054878
    add r1, sp, #0xf
    bl func_0206a1f8
```

**What func_0206a1f8 does with r0**:
- r0 = stream pointer (r10, passed to func_02069ffc)
- Reads pointer from `[r0+0xc]` (stream's current read pointer)
- Copies 1 byte via `func_0200ba70`
- Advances stream pointer

**So func_0206a1f8 is a stream reader**, not the crash function we thought!

**The Actual Crash Function**: Still `func_0206a1f8` at 0x0206a1f8, but it's being called as a **stream reader** here, not with table pointers!

**Where record0[2] is Used**: Must be inside `func_02069ffc` or the objects it allocates/returns.

---

## ⚠️ Task C (Continued): Find Where record0[2] Actually Maps to Table Index

### HYPOTHESIS: r8 is Loop Counter, Not Direct SEQ Field

**Key Finding**: r8 is **NOT** payload[8]/record0[2] directly!

**What r8 Actually Is**:
- Loop counter: 0 to (stream_value - 1)
- Stream value comes from `func_02057728(r10)` - reads 16-bit from r10+0xc
- r10 is a parameter to `func_02057cac` (line 105996)

**What We Need to Find**:
1. Where is `func_02057cac` called from?
2. What is r10 (the stream/parser context)?
3. How does SEQ data flow into r10?
4. **Where does record0[2] actually get used?**

**Current Understanding**:
- r8 is loop iteration count
- Table lookup uses `r8-1` as index
- **If record0[2] is used, it's likely inside `func_02069ffc` or earlier in the parsing chain**

**Next Steps**:
- Find callers of `func_02057cac`
- Trace r10 back to SEQ file loading
- Find where record0[2] is read and used

---

## ✅ Task D: Fast Content Proof - Run Histogram Script

**Script**: `rom_hacking/tools/scan_index8_enum_range.py`

**Status**: Script created, needs to be run

**Expected Output**:
- Histogram of record0[2] values
- Per-type min/max
- Value 0 analysis

**Action**: Run script when SEQ files are available

---

## 📊 Summary: What We've Proven

### ✅ Proven

1. **r8 is loop counter** (0-based, increments to stream_value-1)
2. **Table lookup uses r8-1** (1-based index into table)
3. **Table is dynamically allocated** (func_02058744 allocates, func_020586e8 appends)
4. **Table entries come from func_02069ffc** (not directly from SEQ)
5. **Loop bound comes from stream** (16-bit value read via func_02057728)

### ⚠️ Hypothesis

1. **r8 is NOT payload[8]/record0[2]** - it's a loop counter
2. **record0[2] is used elsewhere** - likely in func_02069ffc or earlier
3. **r10 is SEQ parser context** - needs verification
4. **Table index mapping** - need to find where record0[2] → table index happens

---

## 🎯 Critical Insight

**The table lookup `table[r8-1]` is NOT directly indexed by SEQ payload[8]!**

- r8 = loop iteration (0, 1, 2, ...)
- Table is built by appending objects from func_02069ffc
- **The connection to SEQ payload[8] must be inside func_02069ffc or the objects it creates**

**Next Critical Step**: Trace `func_02069ffc` to see how it uses SEQ data and where record0[2] is actually used.

---

## 📝 Pseudocode Summary

```c
// func_02057cac(ctx, stream, param2, param3)
void func_02057cac(struct* ctx, stream* r10, int r9, int r4) {
    // Read loop count from stream
    int16_t loop_count = func_02057728(r10);  // Reads 2 bytes from r10->ptr
    
    // Allocate table for loop_count entries
    func_02058744(&ctx->table, loop_count);  // Allocates table[loop_count]
    
    // Loop: r8 = 0 to loop_count-1
    for (int r8 = 0; r8 < loop_count; r8++) {
        // Process entry (returns object)
        void* obj = func_02069ffc(r10, r9);
        
        if (obj != NULL) {
            // If not first iteration, link to previous
            if (r8 > 0) {
                void* prev = ctx->table[r8-1];  // ← TABLE LOOKUP
                obj->field_0xc = prev;
                if (prev != NULL) {
                    prev->field_0x10 = obj;
                }
            }
            
            // Append object to table
            func_020586e8(&ctx->table, obj);
        }
    }
}
```

**Key Point**: The table stores objects in order, and `r8-1` indexes the **previous object** for linking, not a SEQ-derived index!

---

**Status**: Task A and B complete, Task C partial, Task D pending script run

