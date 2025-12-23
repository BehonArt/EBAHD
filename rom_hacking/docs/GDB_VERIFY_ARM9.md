# GDB: Verify You're on ARM9

**Settings look correct**: ARM9 port 8765 ✅  
**But PC was**: `0x01ff8030` (not ARM9 range)

---

## ✅ Settings Are Correct

**Your melonDS settings**:
- ARM9 port: 8765 ✅
- ARM7 port: 8766 ✅
- GDB stub: Enabled ✅

**These are correct!**

---

## 🔍 But Check After Connecting

**After running the command file**, the PC should be in ARM9 range.

**If you can type in GDB**, check:

```
info registers
```

**PC should be**:
- `0x02000000+` = ARM9 ✅ (correct!)
- `0x01ff8030` or `0x037F8000+` = ARM7 ❌ (wrong!)

---

## ⚠️ Important: Restart melonDS

**The note says**: "melonDS must be restarted in order for these changes to have effect"

**If you changed any settings**, restart melonDS before connecting GDB!

---

## 🎯 What to Do

1. **Make sure melonDS is restarted** (if you changed settings)
2. **Get to menu** in melonDS
3. **Run command file**:
   ```bash
   gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/melonds.gdb
   ```
4. **Check PC** (if you can type):
   ```
   info registers
   ```

**PC should be `0x02000000+`** (ARM9 range).

---

## 💡 If PC is Still Wrong

**If PC is still `0x01ff8030` or ARM7 range**:

1. **Restart melonDS** (important!)
2. **Double-check** ARM9 port is 8765
3. **Make sure** you're connecting to `localhost:8765` (not 8766)
4. **Try connecting** at different time (menu vs gameplay)

---

## ✅ Next Steps

**Once connected and PC is ARM9 range**:
- Breakpoint should be set
- Game continues
- Navigate to game
- Breakpoint will hit when `func_0206a1f8` is called

---

**Settings look good - just make sure melonDS is restarted and check PC after connecting!**





