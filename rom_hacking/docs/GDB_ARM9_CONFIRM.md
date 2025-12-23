# GDB: Confirm You're on ARM9

**Current PC**: `0x01ff8030` = **ARM7** ❌  
**Need**: `0x02000000+` = **ARM9** ✅

---

## 🔍 How to Check

**After connecting**, immediately check:

```
info registers
```

**Look at PC**:
- `0x02000000` - `0x023FFFFF` = ARM9 ✅ (correct!)
- `0x037F8000+` or `0x01ff8030` = ARM7 ❌ (wrong!)

---

## ✅ If You're on ARM7

**You're connected to wrong port!**

**Check melonDS**:
- Settings → Devtools
- ARM9 port: **8765** ← Connect to this!
- ARM7 port: **8766** ← Not this!

**Reconnect to port 8765** (ARM9).

---

## 🎯 Why This Matters

**SEQ parsing happens on ARM9**, not ARM7:
- `func_0206a1f8` is ARM9 code
- Breakpoint at `0x206a1f8` is ARM9 address
- You need ARM9 to catch it!

**ARM7** = Audio, input, system (not SEQ parsing)

---

## ✅ Quick Test

**After connecting**, check PC:

```
info registers
```

**If PC is `0x02000000+`**, you're on ARM9 ✅  
**If PC is `0x01ff8030` or `0x037F8000+`**, you're on ARM7 ❌

---

**Check melonDS port settings - make sure ARM9 is 8765!**





