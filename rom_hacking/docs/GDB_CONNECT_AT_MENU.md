# GDB: Connect at Menu (No Freeze)

**Problem**: 
- Before game: Nothing to debug
- During game: melonDS freezes

**Solution**: Connect at menu, interrupt immediately

---

## ✅ Correct Sequence

### 1. Get to Menu

1. Start melonDS
2. Select ROM (game starts)
3. **Navigate to main menu** (or song selection)
4. **Leave it there** - stable point

### 2. Connect with Interrupt

**Use command file**:

```bash
gdb-multiarch -q --nx --nh -x rom_hacking/tools/melonds.gdb
```

**The file includes `interrupt`** to stop immediately and avoid freeze.

### 3. Navigate to Game

**After connection**:
- Breakpoint is set
- Game continues
- Navigate to game (select song, etc.)
- Breakpoint will hit when `func_0206a1f8` is called

---

## 🔧 Manual Method

**If command file doesn't work**:

```bash
gdb-multiarch -q --nx --nh
```

**Type** (don't paste):

```
set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765
interrupt
```

**Wait for interrupt to complete**, then:

```
break *0x0206a1f8
continue
```

---

## 💡 Key Points

- **Connect at menu** (stable state)
- **Use `interrupt`** immediately after connect
- **Don't connect during gameplay** (causes freeze)
- **Don't connect before game starts** (nothing to debug)

---

**Try connecting at the menu with the updated command file!**





