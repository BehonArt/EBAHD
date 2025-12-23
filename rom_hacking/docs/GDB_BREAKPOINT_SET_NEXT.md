# GDB: Breakpoint Set - What's Next?

**Status**: ✅ Connected, breakpoint set, game running  
**Next**: Navigate to game, wait for breakpoint to hit

---

## 🎯 What to Do Now

### Step 1: Navigate to Game in melonDS

**In melonDS**:
1. Navigate to song selection
2. **Select "Walkie Talkie Man"**
3. **Select "Normal" difficulty**
4. **Start the song**

**The game will run normally** until `func_0206a1f8` is called.

---

### Step 2: Wait for Breakpoint

**When `func_0206a1f8` is called**, GDB will automatically pause.

**You'll see** in GDB:
```
Breakpoint 1, 0x0206a1f8 in ?? ()
(gdb)
```

**Game will freeze** in melonDS (this is normal - GDB paused it).

---

### Step 3: Inspect r0 (Table Entry Pointer)

**When breakpoint hits**, type in GDB:

```
print/x $r0
```

**This shows** the pointer value from the table lookup (e.g., `0x027c36a8`).

---

### Step 4: Inspect Struct at r0

```
x/16wx $r0
```

**This shows** 16 words (64 bytes) of the struct that `func_0206a1f8` will access.

---

### Step 5: Check Offset 0x0C

```
x/1wx $r0+12
print/x *($r0+12)
```

**This shows** what's at offset 0x0C (the inner pointer that gets loaded).

---

### Step 6: Find Table Base

**Step up to caller**:

```
up
x/20i $pc
```

**Look for** table lookup instructions like:
- `ldr r0, [r1, r2, lsl #2]` (r1 = table base, r2 = index)
- `add r0, r1, r2, lsl #2` then `ldr r0, [r0]`

**If you find table base** (e.g., in r1), inspect it:

```
x/20wx $r1
```

**This shows** the table entries (pointers).

---

## 📊 What We're Looking For

1. **r0 value** - The pointer from table lookup
2. **Struct contents** - What the pointer points to
3. **Offset 0x0C** - The inner pointer (what causes crash if NULL)
4. **Table base** - Where the lookup table is
5. **Table entries** - Which indices map to valid pointers

---

## ⏱️ When Will Breakpoint Hit?

**The breakpoint will hit** when:
- Game is loading/initializing the song
- During GO phase (when notes are being set up)
- When `func_02069ffc` calls `func_0206a1f8`

**It might take a moment** - the function is called during song initialization.

---

## 🔍 If Breakpoint Doesn't Hit

**If you get to gameplay and breakpoint never hits**:

1. **Check breakpoint is set**:
   ```
   info breakpoints
   ```

2. **Try different breakpoint** (caller):
   ```
   break *0x02069ffc
   continue
   ```

3. **Check if game is actually running**:
   ```
   info registers
   ```
   (Should show valid ARM9 registers)

---

## ✅ Success Indicators

**You'll know it worked when**:
- Game pauses in melonDS
- GDB shows "Breakpoint 1, 0x0206a1f8"
- You can inspect registers and memory

**Then you can**:
- See the pointer value
- Inspect the struct
- Find the table base
- Understand the structure

---

**Navigate to the game and wait for the breakpoint to hit!**





