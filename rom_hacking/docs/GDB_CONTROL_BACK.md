# GDB: Get Control Back

**Issue**: Stuck on "Continuing", can't type commands

---

## ✅ Solution: Press Ctrl+C

**In the GDB terminal, press**:
```
Ctrl+C
```

**You'll see**:
```
^C
Program received signal SIGINT, Interrupt.
0x02048420 in ?? ()
(gdb) 
```

**Now you can type commands!**

---

## 🎯 Then Do This

```
(gdb) break *0x0206a1f8
(gdb) continue
```

**Then** navigate to game in melonDS.

---

## 💡 Tip

**If you want to avoid this**, use interrupt in your initial command:

```bash
gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt' -ex 'break *0x0206a1f8' -ex 'continue'
```

**The `interrupt`** stops execution immediately so you have control.

---

**Just press Ctrl+C and you'll get the prompt back!**





