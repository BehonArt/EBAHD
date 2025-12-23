# GDB: ARM9 vs ARM7 - Which One Are You On?

**Your PC**: `0x01ff8610`  
**This is ARM7 range!**

---

## 🔍 How to Tell

**ARM9 code**: `0x02000000` - `0x023FFFFF`  
**ARM7 code**: `0x037F8000` - `0x03807FFF`  
**Your PC**: `0x01ff8610` = **ARM7 range!**

---

## ✅ Fix: Connect to ARM9

**melonDS has TWO GDB stubs**:
- **ARM9 port**: 8765 (game logic, SEQ parsing)
- **ARM7 port**: 8766 (audio, input)

**You need ARM9!**

---

## 🔧 Reconnect to ARM9

**In GDB**:

```
disconnect
target remote localhost:8765
```

**Verify**:

```
info registers
```

**PC should be** `0x02000000+` (ARM9), not `0x01ff8610` (ARM7).

---

## 🎯 Then Set Breakpoint

```
break *0x206a1f8
info breakpoints
continue
```

**Now it should work!**

---

**You're on ARM7 - need to reconnect to ARM9 (port 8765)!**





