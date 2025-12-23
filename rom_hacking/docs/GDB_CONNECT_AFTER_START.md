# GDB: Connect After Game Starts

**Issue**: melonDS starts game immediately, freezes on connect  
**Solution**: Connect after game is running, use interrupt

---

## ✅ Correct Sequence

### 1. Configure melonDS
- Disable JIT ✅ (you did this)
- Enable GDB stub ✅
- Restart melonDS

### 2. Start Game
- Select ROM (game starts automatically)
- Get to menu/selection screen
- **Leave it running**

### 3. Connect GDB with Interrupt

**One-liner** (recommended):
```bash
gdb-multiarch -ex 'target remote localhost:8765' -ex 'interrupt' -ex 'break *0x0206a1f8' -ex 'continue'
```

**Or step-by-step**:
```bash
gdb-multiarch
(gdb) target remote localhost:8765
(gdb) interrupt          # Immediately interrupt to avoid freeze
(gdb) break *0x0206a1f8
(gdb) continue
```

### 4. Navigate to Game
- Select Walkie Talkie Man, Normal
- Game will pause at breakpoint

---

## 🔧 If Still Freezing

**Try**:
1. Different port (8767 instead of 8765)
2. Connect at different time (main menu vs song selection)
3. Check melonDS console for errors
4. Try different melonDS version

**The key**: Use `interrupt` immediately after connecting to avoid freeze!





