# GDB with melonDS: Actual Workflow

**Date**: 2025-01-20  
**Issue**: melonDS starts game immediately, freezes on GDB connect  
**Solution**: Connect after game is running, use interrupt

---

## 🎯 Correct Workflow for melonDS

**melonDS behavior**: Game starts immediately when ROM is selected (no "load" step)

**Solution**: Connect GDB **after** game is running, then interrupt it.

---

## ✅ Step-by-Step (No Freeze)

### Step 1: Configure melonDS

1. **Settings** → **CPU emulation**
   - ❌ JIT recompiler: **Disabled** (you already did this)

2. **Settings** → **Devtools**
   - ✅ **Enable GDB stub**
   - ARM9 port: **8765**
   - ARM7 port: **8766** (or different)

3. **Restart melonDS** (required!)

---

### Step 2: Start Game

1. **Select ROM** in melonDS
2. **Game starts automatically**
3. **Navigate to menu/selection screen**
4. **Leave it running** (don't start song yet)

---

### Step 3: Connect GDB (After Game is Running)

**Open terminal and connect**:

```bash
gdb-multiarch
(gdb) target remote localhost:8765
```

**If it freezes here**, try:
- Wait a moment, then press Enter
- Or use interrupt immediately (see below)

---

### Step 4: Interrupt and Set Breakpoint

**Immediately interrupt** (don't wait):

```
(gdb) interrupt
```

**You should see**: "Program received signal SIGTRAP" or similar

**Then set breakpoint**:

```
(gdb) break *0x0206a1f8
(gdb) continue
```

---

### Step 5: Navigate to Game

**Now**: Navigate to game (select Walkie Talkie Man, Normal, etc.)

**Game will pause** when `func_0206a1f8` is called.

---

## 🔧 Alternative: One-Liner Connect

**If interactive mode freezes**, try one-liner:

```bash
gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt' -ex 'break *0x0206a1f8' -ex 'continue'
```

**This**:
1. Connects
2. Immediately interrupts (avoids freeze)
3. Sets breakpoint
4. Continues

**Then** navigate to game in melonDS.

---

## 🔍 If Still Freezing

### Try Different Port

**Change port in melonDS**:
1. Settings → Devtools
2. Change ARM9 port to **8767**
3. Restart melonDS
4. Connect to 8767:
   ```bash
   gdb-multiarch -ex 'target remote localhost:8767' -ex 'interrupt'
   ```

---

### Check Port Availability

**Windows PowerShell**:
```powershell
Test-NetConnection -ComputerName localhost -Port 8765
```

**If port is in use**, change to different port.

---

### Try Connecting at Different Time

**Connect when**:
- At main menu (not during gameplay)
- At song selection (not during loading)
- At pause screen (if available)

**Avoid connecting**:
- During ROM loading
- During game initialization
- During heavy processing

---

## 💡 Best Practice

**Recommended sequence**:

1. Configure melonDS (disable JIT, enable stub)
2. Restart melonDS
3. Select ROM (game starts)
4. Get to menu/selection
5. **Then** connect GDB with interrupt:
   ```bash
   gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt'
   ```
6. Set breakpoint
7. Continue
8. Navigate to game

**This avoids most freeze issues!**

---

## 🎯 Quick Test

**Test if connection works at all**:

```bash
gdb-multiarch -ex 'target remote localhost:8765' -ex 'monitor help' -ex 'quit'
```

**If this works**, stub is active and connection is good.  
**If this freezes**, there's a deeper issue (port conflict, melonDS bug, etc.).

---

## ⚠️ Known Issues

### melonDS GDB Stub Can Be Finicky

**Some versions** of melonDS have GDB stub issues:
- Freezes on connect
- Connection drops
- Inconsistent behavior

**Workarounds**:
- Try different melonDS version
- Use different port
- Connect at specific times (menu screens)
- Use interrupt immediately after connect

---

## ✅ Success Indicators

**You'll know it's working when**:
- GDB connects without freeze
- `interrupt` command works
- Breakpoints can be set
- `continue` resumes game

**If all these work**, you're good to go!





