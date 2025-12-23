# GDB Quick Commands: After Connection

**Status**: Connected! PC at `0x02048420` ✅

---

## 🔧 Fix Breakpoint

**Set breakpoint manually**:

```
(gdb) break *0x0206a1f8
```

**Verify**:

```
(gdb) info breakpoints
```

---

## 🎯 Continue and Inspect

### 1. Continue

```
(gdb) continue
```

**Then** navigate to game in melonDS.

### 2. When Breakpoint Hits

**Inspect r0** (table entry pointer):

```
(gdb) print/x $r0
(gdb) x/16wx $r0
(gdb) x/1wx $r0+12
```

### 3. Find Table Base

**Step to caller**:

```
(gdb) up
(gdb) x/20i $pc
```

**Look for** table lookup instructions, then:

```
(gdb) x/20wx <table_base>
```

---

## ✅ You're Good!

Connection worked! Just set breakpoint manually and continue.





