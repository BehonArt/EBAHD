# GDB: When Breakpoint Hits - What to Do

**Status**: Breakpoint set, game running  
**Next**: Navigate to game, wait for breakpoint

---

## 🎯 Current Status

✅ GDB connected  
✅ Breakpoint set at `0x0206a1f8`  
✅ Game running (`continue` executed)

---

## 📋 Next Steps

### 1. Navigate to Game

**In melonDS**:
- Select "Walkie Talkie Man"
- Select "Normal"
- Start the song

**Game will run** until breakpoint hits.

---

### 2. When Breakpoint Hits

**GDB will show**:
```
Breakpoint 1, 0x0206a1f8 in ?? ()
(gdb)
```

**Game will freeze** (GDB paused it - this is normal).

---

### 3. Inspect (Copy These Commands)

**When breakpoint hits, type**:

```
print/x $r0          # Pointer value
x/16wx $r0           # Struct contents
x/1wx $r0+12         # Offset 0x0C (inner pointer)
up                    # Step to caller
x/20i $pc            # Find table lookup
```

**If you find table base** (e.g., in r1):

```
x/20wx $r1           # Inspect table
```

---

## ⏱️ Timing

**Breakpoint will hit** during:
- Song initialization
- GO phase setup
- When `func_0206a1f8` is called

**It might take 10-30 seconds** after starting the song.

---

## 🔍 What We're Looking For

1. **r0** = Pointer from table (should be valid, not NULL)
2. **r0+12** = Inner pointer (what gets loaded)
3. **Table base** = Where lookup happens
4. **Table entries** = Which indices are valid

---

**Navigate to game and wait for the breakpoint!**





