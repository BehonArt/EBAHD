# GDB Freeze: Quick Fix

**Issue**: Game freezes when connecting GDB

---

## 🚨 Most Common Cause: JIT Recompiler

**JIT recompiler MUST be disabled when using GDB stub!**

### Fix:

1. **melonDS** → **Settings** → **CPU emulation**
2. **Uncheck "JIT recompiler"** ❌
3. **Settings** → **Devtools**
4. **Check "Enable GDB stub"** ✅
5. **Restart melonDS** (required!)

### Then:

**Option 1: Connect Before ROM**
1. Open melonDS (no ROM loaded yet)
2. Connect GDB:
   ```bash
   gdb-multiarch -ex 'target remote localhost:8765' -ex 'continue'
   ```
3. **Then** select ROM in melonDS (game will start automatically)

**Option 2: Connect After ROM Starts** (Recommended)
1. Select ROM in melonDS (game starts automatically)
2. Get to menu/selection screen
3. Connect GDB:
   ```bash
   gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt'
   ```
4. Set breakpoint:
   ```
   (gdb) break *0x0206a1f8
   (gdb) continue
   ```
5. Navigate to game (select song, etc.)

---

## ✅ If Still Freezing

**Try connecting after game starts**:

1. Start game in melonDS first
2. Get to menu/selection
3. Then connect:
   ```bash
   gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt'
   ```

**This connects and immediately interrupts**, avoiding freeze.

---

## 🔍 Verify Settings

**Check**:
- ❌ JIT recompiler: **Disabled**
- ✅ GDB stub: **Enabled**
- Port: **8765** (ARM9)
- melonDS: **Restarted** after changes

**If all correct and still freezing**, check melonDS console for errors.

