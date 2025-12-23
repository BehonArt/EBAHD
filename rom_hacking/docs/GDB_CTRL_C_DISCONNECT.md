# GDB: Ctrl+C Disconnects - How to Fix

**Issue**: Pressing Ctrl+C disconnects GDB from target  
**Solution**: Use `interrupt` command instead, or check connection first

---

## 🚨 The Problem

**When you press Ctrl+C**:
- GDB disconnects from target
- You see "Disconnected from target"
- Then "The program has no registers now"

**This happens** because Ctrl+C sends SIGINT, which can disconnect the remote target.

---

## ✅ Solution: Use `interrupt` Command

**Instead of Ctrl+C**, type:

```
interrupt
```

**This interrupts execution** without disconnecting.

---

## 🔧 Complete Fix Sequence

### Step 1: Reconnect (If Disconnected)

**If you see "Disconnected from target"**:

```
target remote localhost:8765
```

**Check you're on ARM9**:

```
info registers
```

**PC should be** `0x02000000+` (ARM9), not `0x01ff8610` (ARM7).

**If PC is still ARM7 range**, check melonDS port settings.

---

### Step 2: Set Breakpoint (Fix Syntax)

**The "Invalid hex digit 83" error** suggests address parsing issue.

**Try**:

```
break *0x206a1f8
```

**Or**:

```
break 0x206a1f8
```

**Verify**:

```
info breakpoints
```

**Should show**:
```
Num     Type           Disp Enb Address    What
1       breakpoint     keep y   0x0206a1f8
```

---

### Step 3: Continue

```
continue
```

**Then** navigate to game in melonDS.

---

### Step 4: When You Need to Interrupt

**Don't press Ctrl+C!** Instead:

```
interrupt
```

**This interrupts** without disconnecting.

---

## 🎯 Check Which Processor You're On

**After connecting**, immediately check:

```
info registers
```

**Look at PC**:
- `0x02000000+` = ARM9 ✅ (what you need)
- `0x037F8000+` or `0x01ff8610` = ARM7 ❌ (wrong!)

**If ARM7**, you're on wrong port. Check melonDS:
- ARM9 port should be 8765
- Make sure you're connecting to 8765, not 8766

---

## 💡 Why Ctrl+C Disconnects

**Ctrl+C sends SIGINT** to GDB, which can:
- Disconnect remote targets
- Exit GDB entirely
- Cause connection issues

**Use `interrupt` command** instead - it's safer for remote debugging.

---

## ✅ Recommended Workflow

1. **Connect**: `target remote localhost:8765`
2. **Check PC**: `info registers` (verify ARM9)
3. **Set breakpoint**: `break *0x206a1f8`
4. **Verify**: `info breakpoints`
5. **Continue**: `continue`
6. **Navigate to game**
7. **If need to interrupt**: Use `interrupt` command, not Ctrl+C

---

## 🔍 If Still Having Issues

**If breakpoint still fails** with "Invalid hex digit 83":

**Try different syntax**:

```
break 0x206a1f8
```

**Or**:

```
b *0x206a1f8
```

**Or set at function** (if symbols available):

```
break func_0206a1f8
```

---

**Use `interrupt` command instead of Ctrl+C, and make sure you're on ARM9!**





