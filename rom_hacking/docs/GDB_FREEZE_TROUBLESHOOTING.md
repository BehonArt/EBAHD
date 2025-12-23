# GDB Freeze Troubleshooting

**Date**: 2025-01-20  
**Issue**: Game/emulator freezes when connecting GDB  
**Status**: Common issue, several solutions

---

## 🔍 Common Causes

### 1. GDB Stub Not Properly Enabled
- Stub enabled but emulator not restarted
- Wrong port configured
- Stub conflicts with other settings

### 2. Connection Timing
- Connecting while game is running
- Connecting too early (before ROM loaded)
- Connection interrupts execution

### 3. JIT Recompiler Conflict
- JIT recompiler enabled (conflicts with GDB stub)
- Must disable JIT when using GDB

### 4. Port Already in Use
- Another process using port 8765
- Previous GDB session not closed

---

## ✅ Solutions

### Solution 1: Disable JIT Recompiler

**Critical**: JIT recompiler **cannot** be used with GDB stub!

1. **melonDS Settings** → **CPU emulation**
2. **Disable "JIT recompiler"** ✅
3. **Restart melonDS**

**This is the most common cause of freezes!**

---

### Solution 2: Connect at Right Time

**Don't connect while game is running!**

**Correct sequence**:
1. Enable GDB stub
2. Disable JIT recompiler
3. **Restart melonDS**
4. Load ROM (don't start game yet)
5. **Then connect GDB**
6. Then start game

---

### Solution 3: Check Port Settings

**Verify**:
- ARM9 port: 8765
- ARM7 port: 8766 (or different, doesn't matter)
- GDB stub: Enabled ✅

**Make sure** you're connecting to ARM9 port (8765), not ARM7.

---

### Solution 4: Use Different Connection Method

**Try connecting with `continue` immediately**:

```bash
gdb-multiarch -ex 'target remote localhost:8765' -ex 'continue'
```

**This connects and immediately continues**, avoiding freeze.

---

### Solution 5: Check for Port Conflicts

**Test if port is available**:

```bash
# Windows PowerShell
Test-NetConnection -ComputerName localhost -Port 8765
```

**Or try different port**:
- Change ARM9 port to 8767 in melonDS
- Connect to 8767 instead

---

### Solution 6: Restart Everything

**Full reset**:
1. Close melonDS completely
2. Close any GDB sessions
3. Restart melonDS
4. Enable GDB stub
5. Disable JIT
6. Restart melonDS again
7. Load ROM
8. Connect GDB

---

## 🎯 Recommended Sequence

### Step 1: Configure melonDS

1. **Settings** → **CPU emulation**
   - ❌ **Disable JIT recompiler** (CRITICAL!)
   
2. **Settings** → **Devtools**
   - ✅ **Enable GDB stub**
   - ARM9 port: 8765
   - ARM7 port: 8766

3. **Restart melonDS** (required!)

### Step 2: Load ROM

**Note**: melonDS starts game immediately when ROM is selected!

**Option A: Connect Before ROM**
1. Open melonDS (no ROM yet)
2. Connect GDB first (see Step 3)
3. Then select ROM

**Option B: Connect After ROM** (Recommended)
1. Select ROM in melonDS (game starts)
2. Get to menu/selection screen
3. Then connect GDB (see Step 3)

### Step 3: Connect GDB

```bash
gdb-multiarch
(gdb) target remote localhost:8765
```

**If it freezes here**, try:
- Different port
- Check JIT is disabled
- Restart melonDS

### Step 4: Continue in GDB

```
(gdb) continue
```

**Now** start game in melonDS.

---

## 🔧 Alternative: Connect After Game Starts

**If connecting before game freezes**, try connecting after:

1. Start game in melonDS
2. Get to menu/selection
3. **Then connect GDB**:
   ```bash
   gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt'
   ```

**This connects and immediately interrupts**, avoiding freeze.

---

## ⚠️ Common Mistakes

### ❌ JIT Enabled
**Symptom**: Freeze immediately on connect  
**Fix**: Disable JIT recompiler

### ❌ Connecting While Running
**Symptom**: Game freezes  
**Fix**: Connect before starting, or use interrupt

### ❌ Wrong Port
**Symptom**: Connection refused or freeze  
**Fix**: Use ARM9 port (8765), not ARM7

### ❌ Stub Not Restarted
**Symptom**: No connection  
**Fix**: Restart melonDS after enabling stub

---

## 🔍 Debug Steps

### 1. Verify Stub is Active

**Check melonDS console/log** for GDB stub messages:
- "GDB stub listening on port 8765"
- Or similar confirmation

### 2. Test Connection

**Simple test**:
```bash
gdb-multiarch -ex 'target remote localhost:8765' -ex 'quit'
```

**If this works**, stub is active.  
**If it freezes**, JIT is probably enabled.

### 3. Check melonDS Settings

**Verify**:
- ✅ GDB stub enabled
- ❌ JIT recompiler disabled
- Port 8765 configured
- melonDS restarted after changes

---

## 💡 Best Practice

**Always**:
1. Disable JIT first
2. Enable GDB stub
3. Restart melonDS
4. Load ROM
5. Connect GDB
6. Then start game

**This avoids most freeze issues!**

---

## 🎯 Quick Checklist

- [ ] JIT recompiler disabled?
- [ ] GDB stub enabled?
- [ ] melonDS restarted?
- [ ] ROM loaded (not started)?
- [ ] Connecting to port 8765?
- [ ] No other GDB sessions open?

**If all checked and still freezing**, try different port or check melonDS logs.

