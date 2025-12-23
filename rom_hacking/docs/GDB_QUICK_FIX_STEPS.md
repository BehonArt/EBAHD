# GDB Quick Fix: Step-by-Step

**Problem**: "Undefined command" errors  
**Solution**: Use sterile GDB launch

---

## ✅ Try This First

### Step 1: Sterile Launch

```bash
gdb-multiarch -q --nx --nh
```

### Step 2: Type These Manually (Don't Paste!)

```
set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765
help
```

**If `help` works**, you're good! Continue to step 3.

**If `help` still fails**, try command file (see below).

---

### Step 3: Set Breakpoint

**Type manually**:

```
break *0x0206a1f8
continue
```

**Then** navigate to game in melonDS.

---

## 🔧 Alternative: Use Command File

**If paste still breaks**, use the command file:

```bash
gdb-multiarch -q --nx --nh -x rom_hacking/tools/melonds.gdb
```

**This avoids all paste issues!**

---

## 💡 Key Points

- **`-q --nx --nh`** = no init files, clean start
- **`armv5t`** = correct architecture for DS ARM9
- **Don't paste `(gdb)` prompt** - only paste commands
- **Type manually** if paste doesn't work

---

**Try the sterile launch - that should fix it!**





