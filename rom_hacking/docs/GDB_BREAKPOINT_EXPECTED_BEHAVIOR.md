# GDB: What Should Happen at Breakpoint

**Breakpoint**: `0x206a1f8` (`func_0206a1f8`)  
**When it hits**: During song initialization/GO phase setup

---

## 🎯 What the Breakpoint Does

**The breakpoint is set at** `func_0206a1f8` - the function that:
- Takes a pointer from table lookup (in `r0`)
- Accesses `[r0+12]` (offset 0x0C)
- This is where the Data Abort happens if pointer is NULL

---

## ⏱️ When Should It Hit?

**The breakpoint should hit** during:
- **Song initialization** (when loading chart data)
- **GO phase setup** (when preparing to spawn notes)
- **When `func_02069ffc` calls `func_0206a1f8`**

**Timing**: Usually **before or during the "GO!" screen**, not after gameplay starts.

---

## 🔍 If You Got Past First Break Cutscene

**If you're already playing**, the breakpoint might have:
1. **Hit already** (but you didn't notice - game paused in melonDS)
2. **Missed** (function wasn't called yet, or called before breakpoint was set)
3. **Will hit later** (function called multiple times during song)

---

## ✅ How to Check If Breakpoint Hit

**In GDB**, if you can type:

```
info breakpoints
```

**You should see**:
```
Num     Type           Disp Enb Address    What
1       breakpoint     keep y   0x0206a1f8
```

**If it shows "breakpoint already hit" or hit count > 0**, it already hit!

---

## 🎯 What Happens When Breakpoint Hits

**When breakpoint hits**:
- **Game freezes** in melonDS (GDB paused it)
- **GDB shows**: `Breakpoint 1, 0x0206a1f8 in ?? ()`
- **You can inspect**:
  - `print/x $r0` - Pointer value
  - `x/16wx $r0` - Struct contents
  - `x/1wx $r0+12` - Offset 0x0C

---

## 🔧 If Breakpoint Didn't Hit

**If you're playing and breakpoint never hit**:

1. **Check if it's set**:
   ```
   info breakpoints
   ```

2. **Try different breakpoint** (caller):
   ```
   break 0x2069ffc
   continue
   ```

3. **Restart song** - function might only be called at start

---

## 💡 The Function is Called Multiple Times

**`func_0206a1f8` is called multiple times** during a song:
- Once per note/object being initialized
- During GO phase setup
- When processing chart data

**So it might hit**:
- At song start (most likely)
- During gameplay (if processing more objects)
- Multiple times (once per object)

---

## 🎯 What We're Looking For

**When breakpoint hits**, we want to see:
1. **r0 value** - The pointer from table lookup
2. **Is it NULL?** - If NULL, that's why it crashes
3. **Struct contents** - What the pointer points to
4. **Table base** - Where the lookup happens

**This will tell us** why value 0 is context-dependent!

---

## ✅ Next Steps

**If breakpoint already hit** (game is frozen):
- Check GDB output
- Inspect registers/memory
- Find table base

**If breakpoint didn't hit**:
- Restart song
- Check breakpoint is set
- Try caller breakpoint

---

**The breakpoint should hit during GO phase setup, before gameplay starts!**





