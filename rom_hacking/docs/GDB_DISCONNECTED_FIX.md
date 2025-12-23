# GDB Disconnected: How to Reconnect

**Issue**: Target not responding, disconnected  
**Status**: Need to reconnect

---

## 🔧 Reconnect Steps

### Step 1: Check melonDS

**Make sure melonDS is still running**:
- Is the window responsive?
- Is the game still running?
- If frozen, restart melonDS

---

### Step 2: Quit Current GDB Session

**In GDB, type**:

```
(gdb) quit
```

**Or just close the terminal** and start fresh.

---

### Step 3: Fresh Connection

**Start new GDB session**:

```bash
gdb-multiarch
(gdb) target remote localhost:8765
```

**If connection fails**, melonDS might need restart.

---

### Step 4: If melonDS Froze

**If melonDS is frozen**:
1. Close melonDS completely
2. Restart melonDS
3. Re-enable GDB stub (if needed)
4. Restart melonDS again
5. Select ROM
6. Get to menu
7. **Then** connect GDB

---

## 🎯 Better Approach: Connect More Carefully

**To avoid disconnection issues**, connect when game is at a stable point:

1. **Start game** in melonDS
2. **Get to main menu** (stable state)
3. **Then connect**:
   ```bash
   gdb-multiarch
   (gdb) target remote localhost:8765
   (gdb) interrupt
   ```
4. **Set breakpoint**:
   ```
   (gdb) break *0x0206a1f8
   (gdb) continue
   ```
5. **Navigate to game**

---

## ⚠️ Why Target Stops Responding

**Common causes**:
- Game entered a tight loop
- Exception handler (like our hang!)
- Game crashed
- GDB stub bug in melonDS

**If it happens again**:
- Connect at menu screens (more stable)
- Use breakpoints early (before problematic code)
- Try different melonDS version

---

## ✅ Quick Reconnect

**Just**:
1. Quit GDB: `(gdb) quit`
2. Check melonDS is running
3. Reconnect: `gdb-multiarch` then `target remote localhost:8765`
4. Set breakpoint: `break *0x0206a1f8`
5. Continue: `continue`

**If melonDS froze**, restart it first!





