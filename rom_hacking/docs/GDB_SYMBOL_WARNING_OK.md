# GDB: "No Symbol Table" Warning - It's OK!

**Question**: Should it be saying "No symbol table" error?  
**Answer**: Yes, it's normal and harmless!

---

## ✅ The Warning is Normal

**"No symbol table is loaded"** is just informational - **not an error!**

**For remote debugging** (like melonDS), you don't need symbols:
- You can set breakpoints by address ✅
- You can inspect memory ✅
- You can read registers ✅
- Function names just won't show (shows `??` instead)

**This is fine!** You can debug without symbols.

---

## 🚨 Real Issue: Wrong Processor!

**Your PC**: `0x01ff8030`  
**This is ARM7 range**, not ARM9!

**ARM9 range**: `0x02000000` - `0x023FFFFF`  
**ARM7 range**: `0x037F8000` - `0x03807FFF` (or `0x01ff8030`)

**You're connected to ARM7, but need ARM9!**

---

## ✅ Fix: Check melonDS Port Settings

**melonDS has TWO GDB stubs**:
- **ARM9 port**: 8765 (game logic, SEQ parsing) ← **You need this!**
- **ARM7 port**: 8766 (audio, input) ← **You're on this!**

**Check melonDS**:
1. Settings → Devtools
2. **ARM9 port**: Should be `8765` ✅
3. **ARM7 port**: Should be `8766` (or different)

**Make sure you're connecting to port 8765** (ARM9), not 8766 (ARM7).

---

## 🔧 Reconnect to ARM9

**In GDB** (if you can type), or restart:

```bash
gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/melonds.gdb
```

**Then check**:

```
info registers
```

**PC should be** `0x02000000+` (ARM9), not `0x01ff8030` (ARM7).

---

## 📊 Summary

✅ **"No symbol table"** = Normal, harmless  
❌ **PC at `0x01ff8030`** = Wrong processor (ARM7, need ARM9)

**Fix**: Make sure you're connecting to ARM9 port (8765) in melonDS!

---

**The symbol warning is fine - but you need to be on ARM9, not ARM7!**





