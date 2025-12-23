# GDB: Check If Breakpoint Hit

**Question**: Got past first break cutscene - did breakpoint hit?

---

## 🔍 How to Check

**If you can type in GDB**, check breakpoint status:

```
info breakpoints
```

**Look for**:
- Hit count (how many times it hit)
- Address: `0x0206a1f8`
- Status: enabled/disabled

---

## ⏱️ When It Should Hit

**The breakpoint should hit**:
- **During GO phase** (when "GO!" appears)
- **Before gameplay starts**
- **When initializing notes/chart data**

**If you're already playing**, it might have:
- Hit already (game paused, you didn't notice)
- Missed (called before breakpoint was set)
- Will hit later (function called multiple times)

---

## 🎯 What to Do

### If Game is Frozen/Paused

**Check GDB** - if it shows:
```
Breakpoint 1, 0x0206a1f8 in ?? ()
```

**Then inspect**:
```
print/x $r0
x/16wx $r0
x/1wx $r0+12
```

---

### If Game is Running

**The breakpoint might have**:
- Hit and continued automatically (if you set it to continue)
- Not hit yet (will hit later)
- Missed (function called before breakpoint set)

**Try**:
1. **Restart song** - function called at start
2. **Check breakpoint**: `info breakpoints`
3. **Wait** - function called multiple times

---

## 💡 The Function is Called Multiple Times

**`func_0206a1f8` processes objects**, so it's called:
- At song start (initializing all notes)
- During gameplay (if more objects spawn)
- Multiple times per song

**So breakpoint might hit**:
- At GO phase (most likely)
- During gameplay (less likely)
- Multiple times (once per object)

---

## ✅ What We Need

**When breakpoint hits**, we want:
- **r0** = Pointer from table (should be valid, not NULL)
- **r0+12** = Inner pointer (what gets loaded)
- **Table base** = Where lookup happens

**This explains** why value 0 is context-dependent!

---

**Check `info breakpoints` to see if it hit, or restart song to catch it at start!**





