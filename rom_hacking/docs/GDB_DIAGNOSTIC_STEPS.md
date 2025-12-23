# GDB Diagnostic Steps: Why Breakpoint Doesn't Hit

**Based on ChatGPT's analysis** - 3 common DS-specific gotchas

---

## 🔍 Diagnostic 1: Check Code is Actually There

**After connecting**, check if code is at the address:

```
x/8i 0x0206a1f8
```

**Should see**:
```
0x0206a1f8: push {r4, lr}
0x0206a1fc: mov r4, r0
0x0206a200: ldr r0, [r4, #12]
```

**If you see different code**, it's been copied to ITCM!

**Also check ITCM**:
```
x/8i 0x01ff8000
```

---

## 🔍 Diagnostic 2: Check Registers and CPSR

**Verify processor and mode**:

```
info registers
p/x $cpsr
```

**Look for**:
- PC in ARM9 range (`0x02000000+`)
- CPSR T bit (Thumb mode indicator)
- ARM9 typically runs in ARM state (T bit clear)

---

## 🔍 Diagnostic 3: Try Both ARM and Thumb

**Function might be Thumb mode**:

```
break *0x0206a1f8
break *0x0206a1f9
```

**Check both modes**:
```
set arm force-mode thumb
x/8i 0x0206a1f8
set arm force-mode arm
x/8i 0x0206a1f8
```

---

## ✅ Best Solution: Break on Caller

**Break on `func_02069ffc`** instead:

```
break *0x02069ffc
continue
```

**When it hits**:
```
x/64i $pc              # Find BL to 0206a1f8
si                      # Step to call
info registers r0      # See pointer value
```

**This is more reliable!**

---

## 🎯 Quick Test Script

**Run**:
```bash
gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/bp_test.gdb
```

**This runs all diagnostics automatically!**

---

**Try the diagnostic script - it should reveal the issue!**





