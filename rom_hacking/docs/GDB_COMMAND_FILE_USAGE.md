# GDB: Using Command File (No Typing!)

**Problem**: Can't type into GDB  
**Solution**: Use command file - no typing needed!

---

## ✅ Use Command File

**From workspace root**:

```bash
gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/melonds.gdb
```

**Or simple version**:

```bash
gdb-multiarch -q --nx --nh -x F:/EBAHD/rom_hacking/tools/melonds_simple.gdb
```

**This runs all commands automatically** - no typing!

---

## 📋 What the File Does

1. Sets pagination off
2. Sets confirm off
3. Sets architecture to armv5t
4. Connects to localhost:8765
5. Sets breakpoint at 0x206a1f8
6. Continues execution

**All automatic!**

---

## 🎯 When to Run

**Get melonDS to menu first**, then run the command file.

**The file will**:
- Connect
- Set breakpoint
- Continue
- Wait for breakpoint to hit

**No typing needed!**

---

## 🔧 If File Path Doesn't Work

**Try relative path** (from workspace root):

```bash
cd F:/EBAHD
gdb-multiarch -q --nx --nh -x rom_hacking/tools/melonds.gdb
```

---

## 💡 Why This Works

**Command file**:
- Avoids typing issues
- Avoids paste problems
- Runs commands automatically
- No terminal input needed

**Perfect for MSYS2 terminal issues!**

---

**Use the command file - it solves all typing problems!**





