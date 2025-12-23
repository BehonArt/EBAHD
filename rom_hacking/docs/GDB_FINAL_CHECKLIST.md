# GDB: Final Checklist

**Before connecting**, verify:

---

## ✅ Pre-Flight Checklist

- [ ] **JIT recompiler**: Disabled ✅
- [ ] **GDB stub**: Enabled ✅
- [ ] **ARM9 port**: 8765 ✅
- [ ] **ARM7 port**: 8766 ✅
- [ ] **melonDS**: Restarted after any changes ✅
- [ ] **Game**: At menu/stable screen ✅

---

## 🎯 Connect Sequence

1. **Get to menu** in melonDS
2. **Run command file**:
   ```bash
   gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/melonds.gdb
   ```
3. **Check PC** (if possible):
   - Should be `0x02000000+` (ARM9)
   - Not `0x01ff8030` or `0x037F8000+` (ARM7)

---

## 🔍 What Should Happen

**After command file runs**:
- ✅ Connects to ARM9 (port 8765)
- ✅ Sets breakpoint at `0x206a1f8`
- ✅ Continues execution
- ✅ Game runs normally
- ✅ Breakpoint hits when `func_0206a1f8` is called

---

## ⚠️ If PC is Wrong

**If PC is ARM7 range**:
1. Restart melonDS
2. Verify ARM9 port is 8765
3. Reconnect

---

## ✅ Success Indicators

- PC in `0x02000000+` range (ARM9)
- No "invalid hex digit" errors
- Breakpoint set (check with `info breakpoints` if possible)
- Game continues running

---

**Your settings look correct - just restart melonDS and try again!**





