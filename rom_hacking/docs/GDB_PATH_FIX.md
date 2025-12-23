# GDB Path Fix: Command File Not Found

**Issue**: `rom_hacking/tools/melonds.gdb: No such file or directory`  
**Solution**: Use absolute path or change directory first

---

## ✅ Solution 1: Use Absolute Path

**From anywhere**:

```bash
gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/melonds.gdb
```

**Or Windows path**:

```bash
gdb-multiarch -q --nx --nh -x F:\EBAHD\rom_hacking\tools\melonds.gdb
```

---

## ✅ Solution 2: Change Directory First

**Change to workspace root**:

```bash
cd F:/EBAHD
gdb-multiarch -q --nx --nh -x rom_hacking/tools/melonds.gdb
```

---

## ✅ Solution 3: Type Commands Manually (Easiest)

**Since you're already in GDB**, just type the commands:

```
set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765
interrupt
break *0x0206a1f8
continue
```

**No file needed!**

---

## ⚠️ Note: You're Already in GDB

**You're seeing `(gdb)` prompt** - that means GDB is already running!

**Don't type `gdb-multiarch` inside GDB** - that's the program name, not a GDB command.

**Just type the commands directly** at the `(gdb)` prompt.

---

## 🎯 Quick Fix: Type Commands Now

**Since GDB is already running**, just type:

```
set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765
interrupt
break *0x0206a1f8
continue
```

**This will work!**





