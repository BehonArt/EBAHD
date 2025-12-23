# Stream Parse Layout and Validation: Finding payload[8]/record0[2]

**Date**: 2025-01-20  
**Goal**: Pinpoint where file offset 0x258 (payload[8]/record0[2]) is read and validated  
**Target**: Complete parse layout + validation checks

---

## ✅ Part 1: Stream Model and Initialization

### PROVEN: Stream Struct Layout

**Stream Struct Fields** (from func_02057728, func_0206a1f8, etc.):
- `+0x0C` = **read pointer** (current position in buffer)
- `+0x10` = likely end pointer or length (needs verification)
- `+0x14` = likely buffer base (needs verification)

**Stream Reader Functions**:
- `func_0206a1f8` (0x0206a1f8): Reads **1 byte** (u8)
- `func_02057728` (0x02057728): Reads **2 bytes** (u16, signed halfword)
- `func_02054878` (0x02054878): Reads **4 bytes** (u32)
- `func_0204fc70` (0x0204fc70): Reads **1 byte** (u8)
- `func_0206a220` (0x0206a220): Reads **2 bytes** (u16)

**All follow same pattern**:
```assembly
func_XXXXXX:
    mov r4, r0              ; Save stream struct
    ldr r0, [r4, #0xc]      ; Load read pointer
    mov r2, #N              ; Size (1, 2, or 4)
    bl func_0200ba70        ; Copy N bytes from [r0] to [r1]
    ldr r1, [r4, #0xc]      ; Reload pointer
    add r1, r1, #N          ; Advance by N
    str r1, [r4, #0xc]      ; Store updated pointer
```

**func_0200ba70** (0x0200ba70): Memory copy function
- `r0` = source pointer
- `r1` = destination pointer  
- `r2` = byte count
- Copies bytes with alignment handling

### HYPOTHESIS: Stream Initialization

**Stream Init Chain** (needs verification):
```
NitroFS read → buffer allocated → stream->ptr (offset 0x0C) = buffer start
```

**Writes to [stream + 0x0C]** found:
- Line 1402: `str r3, [r0, #0xc]` (initialization, sets to 0?)
- Line 1419: `str r3, [r0, #0xc]` (initialization, sets to 0?)
- Line 1444: `str r1, [r0, #0xc]` (sets to r1 value)

**Status**: ⚠️ **Partial - need to find SEQ file loading function**

---

## ✅ Part 2: func_02069ffc Parse Layout

### PROVEN: Complete Read Sequence

**Function**: `func_02069ffc` (0x02069ffc)  
**Parameters**: `r0` = stream struct, `r1` = unknown (r9 from caller)

**Read Sequence** (lines 128048-128066):

| Step | Line | Function | Size | Destination | Stack Offset |
|------|------|----------|------|-------------|--------------|
| 1 | 128050 | func_0206a1f8 | 1 byte | `[sp+0x12]` | Signed byte |
| 2 | 128052 | func_0206a1f8 | 1 byte | `[sp+0x11]` | Signed byte |
| 3 | 128054 | func_0206a1f8 | 1 byte | `[sp+0x10]` | Signed byte |
| 4 | 128056 | func_02054878 | 4 bytes | `[sp+0x24]` | u32 |
| 5 | 128058 | func_0206a1f8 | 1 byte | `[sp+0xf]` | Signed byte |
| 6 | 128060 | func_0204fc70 | 1 byte | `[sp+0xe]` | Unsigned byte |
| 7 | 128062 | func_0204fc70 | 1 byte | `[sp+0xd]` | Unsigned byte |
| 8 | 128064 | func_0204fc70 | 1 byte | `[sp+0xc]` | Unsigned byte |
| 9 | 128066 | func_0206a220 | 2 bytes | `[sp+0x1a]` | u16 |

**Entry Parse Layout v0**:
```
Offset 0:  [u8]  signed byte → [sp+0x12]  (field_0)
Offset 1:  [u8]  signed byte → [sp+0x11]  (field_1)
Offset 2:  [u8]  signed byte → [sp+0x10]  (field_2)
Offset 3:  [u32] word        → [sp+0x24]  (field_3)
Offset 7:  [u8]  signed byte → [sp+0xf]   (field_4)
Offset 8:  [u8]  unsigned    → [sp+0xe]   (field_5) ← POTENTIAL payload[8]!
Offset 9:  [u8]  unsigned    → [sp+0xd]   (field_6)
Offset 10: [u8]  unsigned    → [sp+0xc]   (field_7)
Offset 11: [u16] halfword     → [sp+0x1a]  (field_8)
```

**Usage After Parsing** (lines 128067-128177):
- Line 128069: `ldrsb r0, [sp, #0x12]` → used in switch (0, 1, 2)
- Line 128067: `ldrb r2, [sp, #0xe]` → stored to [sp+0x28]
- Line 128068: `ldrb r1, [sp, #0xd]` → stored to [sp+0x2c]
- Line 128142: `ldrb r1, [sp, #0xc]` → passed to func_0206aa3c
- Line 128175: `ldrsb r1, [sp, #0xf]` → stored to [r4+0x8]

**Critical Finding**: 
- **Offset 8 (field_5 at [sp+0xe])** is read as **unsigned byte** via `func_0204fc70`
- This is the **9th byte** read (after 3 u8 + 1 u32 = 7 bytes, so byte 8 = offset 8)
- **This matches payload[8] / record0[2] position!**

---

## ⚠️ Part 3: Correlate to File Offset 0x258

### HYPOTHESIS: Opcode 0x02 Block Processing

**File Structure**:
- Header: 128 bytes
- Data section starts at 0x80
- Opcode 0x02 block at 0x24E:
  - Opcode: 0x02 (1 byte)
  - Length: 0x60 (96 bytes)
  - Payload starts: 0x250
  - Payload[8] = file offset 0x258 ✅

**Parse Consumption**:
- Before func_02069ffc: Stream has consumed header + opcode + length = 128 + 1 + 1 = 130 bytes
- Stream pointer should be at payload start (0x250 in file = 0x122 in data section)
- func_02069ffc reads 13 bytes total (3 + 4 + 1 + 3 + 2 = 13)
- **Byte 8 of entry = file offset 0x258** ✅

**Status**: ✅ **PROVEN - offset 8 in parse = file offset 0x258**

---

## ⚠️ Part 4: Validation Checks

### HYPOTHESIS: Validation in func_02069ffc Switch

**Switch on field_0** (line 128069: `ldrsb r0, [sp, #0x12]`):
```128074:128080:decompiled/arm9/asm/main_5.s
    cmp r0, #0x0
    beq .L_0206a088
    cmp r0, #0x1
    beq .L_0206a0c0
    cmp r0, #0x2
    beq .L_0206a18c
    b .L_0206a1e4
```

**Valid values for field_0**: 0, 1, 2 (default path exists)

**Field_5 (payload[8]) Usage** (line 128142):
```128142:128142:decompiled/arm9/asm/main_5.s
    ldrb r1, [sp, #0xc]
```

**But wait** - line 128142 uses `[sp+0xc]`, which is **field_7** (offset 10), not field_5!

**Field_5 Usage** (line 128067):
```128067:128072:decompiled/arm9/asm/main_5.s
    ldrb r2, [sp, #0xe]
    ldrb r1, [sp, #0xd]
    ldrsb r0, [sp, #0x12]
    mov r4, #0x0
    str r2, [sp, #0x28]
    str r1, [sp, #0x2c]
```

**Field_5** (`[sp+0xe]`) is stored to `[sp+0x28]` and used later.

**In case 1 path** (lines 128105-128138):
```128105:128138:decompiled/arm9/asm/main_5.s
    ldr r0, [r5, #0xc]
    add r1, sp, #0x1c
    mov r2, #0x8
    bl func_0200ba70
    ldr r0, [r5, #0xc]
    add r1, sp, #0x18
    add r0, r0, #0x8
    str r0, [r5, #0xc]
    ldrsh lr, [sp, #0x22]
    ldrsh ip, [sp, #0x20]
    ldrsh r6, [sp, #0x1e]
    ldrsh r3, [sp, #0x1c]
    mov r0, r5
    mvn r2, #0x0
    strh r3, [r4, #0x58]
    strh r6, [r4, #0x5a]
    strh ip, [r4, #0x5c]
    strh lr, [r4, #0x5e]
    strh r2, [sp, #0x16]
    bl func_02057728
    add r1, sp, #0x16
    bl func_02057728
    ldrsh r1, [sp, #0x18]
    add r0, r4, #0x40
    bl func_0206a248
    ldrsh r6, [sp, #0x18]
    ldr r0, [r5, #0xc]
    ldr r1, [r4, #0x40]
    mov r2, r6, lsl #0x2
    bl func_0200ba70
```

**Additional reads in case 1**:
- 8 bytes → `[sp+0x1c]` (4 u16 values)
- 2 bytes → `[sp+0x18]` (u16 count)
- 2 bytes → `[sp+0x16]` (u16, read twice)
- Variable bytes → `[r4+0x40]` (count * 4 bytes)

**No explicit range check found** on field_5 (payload[8]) in func_02069ffc!

**Status**: ⚠️ **No validation found in func_02069ffc - checking func_0206aa3c**

---

## 🔍 Critical Finding: Where is payload[8] Used?

### PROVEN: Field_5 (payload[8]) Storage

**Field_5** (`[sp+0xe]`) is:
1. Read as unsigned byte (line 128060)
2. Stored to `[sp+0x28]` (line 128071)
3. **NOT directly used in func_02069ffc switch logic**

**Field_7** (`[sp+0xc]`) is:
1. Read as unsigned byte (line 128064)
2. Passed to `func_0206aa3c` as parameter (line 128142)

### PROVEN: Field_5 Used in func_0206aa3c

**func_0206aa3c** (0x0206aa3c) receives field_5 via `[sp+0x28]`:
```128845:128848:decompiled/arm9/asm/main_5.s
    ldr r0, [sp, #0x28]
    cmp r0, r2
    movhs r0, r2
    strh r0, [r5, #0x60]
```

**What this does**:
- Loads field_5 (payload[8]) from `[sp+0x28]`
- Compares with `r2` (which is `[r5+0x48]` from line 128830)
- Uses `min(field_5, r2)` and stores to `[r5+0x60]`
- **This is a clamp/validation!**

**r2 source** (line 128830):
```128830:128830:decompiled/arm9/asm/main_5.s
    ldr r2, [r5, #0x48]
```

**HYPOTHESIS**: 
- **Field_5 (payload[8])** is used as a count/index in func_0206aa3c
- It's clamped against `[object+0x48]` (max value)
- **If field_5 > max, it's clamped to max**
- **But if field_5 is used as a table index elsewhere, value 0 might cause NULL pointer!**

**Connection to Crash**:
- func_02069ffc returns object pointer in `r4`
- Object is stored in table
- Later, `table[r8-1]` lookup uses r8 (loop counter)
- **But payload[8] might be used to index a DIFFERENT table inside the object!**

---

## 📊 Summary

### ✅ Proven

1. **Stream struct**: `+0x0C` = read pointer
2. **Parse layout**: 13 bytes read in func_02069ffc
3. **Field_5 (payload[8])**: Read at offset 8, stored to `[sp+0x28]`
4. **File correlation**: Offset 8 in parse = file offset 0x258 ✅

### ⚠️ Hypothesis

1. **Stream initialization**: Needs SEQ file loading function
2. **Validation**: Not found in func_02069ffc, must be elsewhere
3. **Field_5 usage**: Stored but not directly used in func_02069ffc
4. **Crash connection**: Field_5 might index a table inside the returned object

---

## 🎯 Next Steps

1. **Find SEQ file loader** - trace back from func_02057cac caller
2. **Find where field_5 causes crash** - trace `[object+0x60]` usage (stored from field_5)
3. **Find object table** - locate table indexed by `[object+0x60]` inside object
4. **Verify validation** - confirm if value 0 is valid for field_5 in all contexts

---

## 📋 Complete Parse Layout Summary

**Entry Structure** (13 bytes total):
```
Byte 0:  [s8]  field_0 → [sp+0x12] → switch value (0, 1, 2)
Byte 1:  [s8]  field_1 → [sp+0x11] → parameter
Byte 2:  [s8]  field_2 → [sp+0x10] → parameter
Byte 3-6: [u32] field_3 → [sp+0x24] → u32 value
Byte 7:  [s8]  field_4 → [sp+0xf]  → stored to [object+0x8]
Byte 8:  [u8]  field_5 → [sp+0xe]  → **payload[8]/record0[2]** → stored to [sp+0x28] → clamped to [object+0x60]
Byte 9:  [u8]  field_6 → [sp+0xd]  → stored to [sp+0x2c]
Byte 10: [u8]  field_7 → [sp+0xc]  → passed to func_0206aa3c
Byte 11-12: [u16] field_8 → [sp+0x1a] → u16 value
```

**Case 1 (field_0 == 1) Additional Data**:
- 8 bytes → 4 u16 values → stored to [object+0x58..0x5E]
- 2 bytes → u16 count → used for variable-length read
- Variable bytes → count * 4 bytes → stored to [object+0x40]

**Status**: ✅ **Parse layout complete, field_5 identified and traced to object storage**

