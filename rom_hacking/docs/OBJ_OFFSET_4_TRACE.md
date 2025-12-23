# Tracing [obj+0x4] Assignment

**Date**: 2025-01-24  
**Goal**: Find where `[obj+0x4]` is set - this is the key pointer that `func_02027eb8` reads from  
**Status**: In Progress

---

## 🔍 Current Understanding

### What We Know

1. **`func_02027eb8` reads from `[[obj+0x4]]`**:
   - Line 46105: `ldr r1, [r1, #0x4]` - loads pointer from `[obj+0x4]`
   - Line 46107: `ldrb r0, [r1, #0x0]` - reads byte 0 (becomes `[obj+0x6A]`)
   - Line 46120: `ldrb r2, [r1, #0x1]` - reads byte 1 (becomes `[obj+0x68]`)
   - Line 46122: `add r0, r1, #0x2` - pointer to byte 2+ (becomes `[obj+0x60]` via `func_020266b4`)

2. **Object Construction Path (Case 1)**:
   - `func_02069ffc` creates object via `func_0206a948`
   - Calls `func_0206aa3c` with object
   - `func_0206aa3c` calls `func_0206ac74` then `func_020678c4`
   - Object is returned and stored in table

3. **`[obj+0x40]` is set from stream data**:
   - Line 128128: `add r0, r4, #0x40` - pointer to `[obj+0x40]`
   - Line 128129: `bl func_0206a248` - allocates/grows buffer
   - Line 128132-128134: Copies data from stream to `[obj+0x40]`

### Hypothesis

**`[obj+0x4]` might point to**:
1. `[obj+0x40]` buffer (the data copied from stream)
2. A different buffer allocated elsewhere
3. Stream data directly (unlikely, as stream advances)
4. Another object's data

---

## 🔎 Search Results

### Functions Checked

1. **`func_020676d8`** (called by `func_0206a948`):
   - Line 125009: `ldr r2, [r4, #0x4]` - READS from `[obj+0x4]`, doesn't set it
   - Modifies bits in `[obj+0x4]` but doesn't set initial value

2. **`func_02068140`** (called by `func_0206aa3c`):
   - Line 125775: `ldr ip, [r0, #0x4]` - READS from `[obj+0x4]`
   - Line 125784: `str r1, [r0, #0x4]` - WRITES to `[obj+0x4]`!
   - **This modifies `[obj+0x4]` but reads it first - so it's not the initial setter**

3. **`func_0206a270`** (called by `func_0206a248`):
   - Line 128232: `ldr r0, [r6, #0x4]` - READS from `[r6, #0x4]` (buffer struct, not object)
   - This is for buffer management at `[obj+0x40]`, not object `[obj+0x4]`

4. **`func_0206ac74`** (called in `func_0206aa3c`):
   - Line 128997: `ldreq r0, [r10, #0x4]` - READS from `[obj+0x4]`
   - Line 129000: `ldr r0, [r10, #0x4]` - READS from `[obj+0x4]` again
   - **Uses existing value, doesn't set it**

### Key Finding: `func_02068140` Modifies `[obj+0x4]`

**`func_02068140`** (called by `func_0206aa3c`):
- Line 125775: `ldr ip, [r0, #0x4]` - loads existing value
- Line 125784: `str r1, [r0, #0x4]` - stores modified value
- **Modifies bits in `[obj+0x4]` but doesn't set initial pointer value**
- Also sets `[obj+0x18]`, `[obj+0x1c]`, `[obj+0x20]` from `[r3]` (parameter)

### Missing: Initial Assignment

**We haven't found where `[obj+0x4]` is initially set to point to data!**

**Hypothesis**: `[obj+0x4]` might be:
1. Set to point to `[obj+0x40]` buffer after it's filled (not found yet)
2. Set from a parameter passed to object construction (need to check callers)
3. Set conditionally when object is used (check `func_020268c8` / `func_02026c50` before calling `func_02027eb8`)

---

## 🎯 Next Steps

1. **Check `func_0206ac74`** - called right before `func_020678c4` in `func_0206aa3c`
2. **Check object initialization in `func_0206a948`** - might set `[obj+0x4]` to NULL or initial value
3. **Check if `[obj+0x4]` is set from `[obj+0x40]`** - maybe after buffer is filled
4. **Check callers of `func_02027eb8`** - see what `[obj+0x4]` value is when it's called

---

## 📋 Functions to Examine

- [ ] `func_0206ac74` - called in `func_0206aa3c` before `func_020678c4`
- [ ] `func_0206a948` - object constructor, check if it initializes `[obj+0x4]`
- [ ] `func_0206cd08` - called in `func_0206a948` with `r0 = r4 + 0x40`
- [ ] `func_0206ce14` - called in `func_0206a948` with `r0 = r4 + 0x64`
- [ ] `func_0206cf1c` - called in `func_0206a948` with `r0 = r4 + 0x70`

---

**Status**: Searching for initial assignment of `[obj+0x4]`

