# ChatGPT: Breakpoint Not Hitting - Quick Summary

**Issue**: Breakpoint at `0x206a1f8` never hits, level loads normally  
**Need**: Help understanding why and alternative approaches

---

## The Problem

- ✅ Breakpoint set: `break 0x206a1f8`
- ✅ Game runs normally
- ✅ Level loads completely
- ❌ Breakpoint never triggers

**We've tried**: Different syntax, connecting at different times, verifying breakpoint is set.

---

## What We Know

**Function**: `func_0206a1f8` at `0x0206a1f8`
- Called from `func_02069ffc` (line 128050)
- Takes pointer in `r0` from table lookup
- Accesses `[r0+12]` - crashes if NULL
- Should be called during GO phase setup

**From hang snapshot**: We know it crashes when `r0` is NULL (Data Abort).

---

## Possible Issues

1. **Wrong processor?** - PC sometimes shows ARM7 range (`0x01ff8030`)
2. **Breakpoint not active?** - Shows as set but doesn't hit
3. **Called before breakpoint?** - Function called during ROM loading?
4. **Not called in this context?** - Only for certain songs/difficulties?
5. **Address wrong?** - Different memory region or relocated?

---

## Questions

1. Why isn't breakpoint hitting?
2. How to verify we're on ARM9?
3. When is `func_0206a1f8` actually called?
4. Alternative approaches (static analysis, different breakpoint)?
5. Is address `0x0206a1f8` correct?

---

## What We Need

**To find the table**, we need to inspect `r0` when `func_0206a1f8` is called. But breakpoint won't hit, so we're stuck.

**Any help would be appreciated!**





