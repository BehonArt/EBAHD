# GDB: Safe Commands (No Disconnect)

**Problem**: Ctrl+C disconnects  
**Solution**: Use safe commands

---

## ✅ Safe Commands

**To interrupt** (don't use Ctrl+C):
```
interrupt
```

**To check status**:
```
info registers
info breakpoints
```

**To continue**:
```
continue
```

**To disconnect** (when done):
```
disconnect
quit
```

---

## ❌ Avoid

**Don't use Ctrl+C** - it disconnects!

**Use `interrupt` command** instead.

---

## 🎯 Quick Reference

**After connecting**:
1. `info registers` - Check PC (should be ARM9: 0x02000000+)
2. `break *0x206a1f8` - Set breakpoint
3. `info breakpoints` - Verify
4. `continue` - Resume
5. `interrupt` - Stop (not Ctrl+C!)

---

**Use `interrupt` command, not Ctrl+C!**





