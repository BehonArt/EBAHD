# GDB Stuck on "Continuing": How to Get Control Back

**Issue**: GDB says "Continuing" and won't accept input  
**Solution**: Interrupt execution with Ctrl+C

---

## 🔧 Quick Fix

**Press Ctrl+C** in the GDB terminal.

**You should see**:
```
^C
Program received signal SIGINT, Interrupt.
0x02048420 in ?? ()
(gdb) 
```

**Now you can type commands!**

---

## ✅ Then Set Breakpoint

**Once you have the prompt back**:

```
(gdb) break *0x0206a1f8
(gdb) info breakpoints
(gdb) continue
```

---

## 💡 Why This Happens

**"Continuing"** means GDB is waiting for:
- A breakpoint to hit
- The program to stop
- An exception to occur

**Until then**, it won't accept input.

**Ctrl+C** interrupts execution and gives you control back.

---

## 🎯 Full Sequence

1. **Connect** (you did this ✅)
2. **Press Ctrl+C** to interrupt
3. **Set breakpoint**: `break *0x0206a1f8`
4. **Continue**: `continue`
5. **Navigate to game** in melonDS
6. **Breakpoint will hit** when `func_0206a1f8` is called

---

## ⚠️ If Ctrl+C Doesn't Work

**Try**:
- Press Ctrl+C multiple times
- Close GDB and reconnect
- Check if melonDS is frozen (might need to restart)

**Usually Ctrl+C works** - just press it once and wait a moment!





