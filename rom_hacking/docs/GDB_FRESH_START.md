# GDB: Fresh Start After Disconnect

**Issue**: Disconnected, "Undefined command" errors  
**Solution**: Start fresh

---

## ✅ Quick Fix

### 1. Quit Current GDB

**Type**:
```
(gdb) quit
```

**Or close terminal** and start new one.

---

### 2. Check melonDS

**Is melonDS still running?**
- If frozen → Restart melonDS
- If running → Continue to step 3

---

### 3. Fresh Connection

**New terminal**:

```bash
gdb-multiarch
(gdb) target remote localhost:8765
```

**If this fails**:
- melonDS might need restart
- Or GDB stub disabled

---

### 4. Set Breakpoint

```
(gdb) interrupt
(gdb) break *0x0206a1f8
(gdb) continue
```

---

## 🎯 Recommended: Connect at Menu

**To avoid disconnection**:
1. Get to **main menu** in melonDS (stable state)
2. **Then** connect GDB
3. Set breakpoint
4. Continue
5. Navigate to game

**Menu screens are more stable** than during gameplay.

---

## 💡 Why "Undefined command" Errors?

**After disconnect**, GDB might be in weird state.

**Solution**: Just quit and start fresh. Clean slate works better!

---

**Quit GDB, check melonDS, reconnect fresh!**





