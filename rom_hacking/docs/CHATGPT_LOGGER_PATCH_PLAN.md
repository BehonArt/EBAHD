# ChatGPT Handoff: Logger Patch for `func_020267a4`

Date: 2025-01-24  
Goal: Capture runtime table values that feed `[Outer+0x4]` via `func_020267a4` using a minimal ARM logger.

## Current Findings (static)
- `func_020267a4` overwrites `[Outer+0x4]` after a binary search (`func_02026740`) on 12-byte entries: `[0]=start/vtable`, `[4]=flags+size (bit0 inline)`, `[8]=ptr/inline`.
- `func_02027f58` sets `[Outer+0xC]` and `[Outer+0x10]` both to `0x020A7380` (code), making range_size = 0. Likely wrong at runtime (overlay/alt copy).
- Naive 12-byte table scan over first ~3MB of both arm9 bins found ~3922 loose hits; nothing definitive.

## Logger Plan (minimal, robust)
- Log buffer: `LOG_BASE = 0x023FE000` (safer than 0x23FF000; relocate to free BSS if needed).
- Layout (u32):
  - +0x00 magic `0x4C4F4731`
  - +0x04 search key (r4)
  - +0x08 Outer (r9)
  - +0x0C table base (r0 after `ldr [r9,#0xC]`)
  - +0x10 table end  (r1 after `ldr [r9,#0x10]`)
  - +0x14 range_size (r5 after `sub r5,r1,r0`)
  - +0x18 r1_before_call (actual r1 passed to `func_02026740`, tapped immediately before `bl`)
  - +0x1C entry ptr return (r0 after `func_02026740`)
  - +0x20 entry[0], +0x24 entry[4], +0x28 entry[8] (if r0 != 0)

## Hook Sites in `func_020267a4` (ARM state)
- PRE1: `0x020267E8` (overwrites `smull r2, r1, r3, r5`)
- PRE2: `0x020267F4` (overwrites `add r1, r3, r1, asr #1`, just before `bl func_02026740`)
- POST: `0x020267FC` (overwrites `cmp r0, #0`, right after the `bl`)

## Code Cave (ARM9 main bin)
- Zeroed run near end: choose `CAVE_ADDR = 0x020B1600` (in a 0x284-byte zero block at 0x020B1549..0x020B17CC).

## armips Patch (ready)
```asm
.arm
.open "rom_extract/eba/arm9/arm9.bin", "rom_extract/eba/arm9/arm9_patched.bin", 0x02000000

.definelabel LOG_BASE,      0x023FE000
.definelabel MAGIC_LOG1,    0x4C4F4731
.definelabel CAVE_ADDR,     0x020B1600

.definelabel HOOK_PRE1,     0x020267E8
.definelabel HOOK_PRE1_RET, 0x020267EC
.definelabel HOOK_PRE2,     0x020267F4
.definelabel HOOK_PRE2_RET, 0x020267F8
.definelabel HOOK_POST,     0x020267FC
.definelabel HOOK_POST_RET, 0x02026800

.org HOOK_PRE1
    bl log_267a4_pre1        ; replaces smull r2, r1, r3, r5

.org HOOK_PRE2
    bl log_267a4_pre2        ; replaces add r1, r3, r1, asr #1

.org HOOK_POST
    bl log_267a4_post        ; replaces cmp r0, #0

.org CAVE_ADDR
log_267a4_pre1:
    stmdb sp!, {r0,r3,r4,r5,r12,lr}
    ldr   r12, =LOG_BASE
    ldr   r2,  =MAGIC_LOG1
    str   r2,  [r12, #0x00]
    str   r4,  [r12, #0x04]
    str   r9,  [r12, #0x08]
    str   r0,  [r12, #0x0C]
    str   r1,  [r12, #0x10]
    str   r5,  [r12, #0x14]
    ldmia sp!, {r0,r3,r4,r5,r12,lr}
    smull r2, r1, r3, r5     ; original
    b     HOOK_PRE1_RET

.align 2
log_267a4_pre2:
    stmdb sp!, {r0,r2,r3,r12,lr}
    add   r1, r3, r1, asr #1 ; original
    ldr   r12, =LOG_BASE
    str   r1,  [r12, #0x18]
    ldmia sp!, {r0,r2,r3,r12,lr}
    b     HOOK_PRE2_RET

.align 2
log_267a4_post:
    stmdb sp!, {r1-r3,r12,lr} ; r0 live
    ldr   r12, =LOG_BASE
    str   r0,  [r12, #0x1C]
    cmp   r0, #0
    beq   1f
    ldr   r1, [r0, #0]
    ldr   r2, [r0, #4]
    ldr   r3, [r0, #8]
    str   r1, [r12, #0x20]
    str   r2, [r12, #0x24]
    str   r3, [r12, #0x28]
1:  ldmia sp!, {r1-r3,r12,lr}
    cmp   r0, #0              ; original
    b     HOOK_POST_RET

.close
```

## Readback
- `x/12wx 0x023FE000`
- Fields: magic, key, outer, base, end, range_size, r1_before_call, entry_ptr, entry[0/4/8].

## Optional Hex/IPS
- If needed, compute three ARM `BL` words from each HOOK_* to `CAVE_ADDR + offset_of_log_*`. Formula: `word = 0xEB000000 | (((target - (pc+8)) >> 2) & 0xFFFFFF)` (little-endian).
- Precomputed BL encodings (little-endian bytes in parens):
  - HOOK_PRE1 (0x020267E8 → 0x020B1600): `0xEB022B84` (`842B02EB`)
  - HOOK_PRE2 (0x020267F4 → 0x020B1638): `0xEB022B8F` (`8F2B02EB`)
  - HOOK_POST (0x020267FC → 0x020B1654): `0xEB022B94` (`942B02EB`)

## Review notes (from ChatGPT correctness pass)
- Hook sites chosen are safe; overwritten instructions are re-emitted in the stubs before returning to their original flow.
- ARM state/branch reachability confirmed for cave at `0x020B1600`.
- Optional niceties (not required):
  - Log `r2` at PRE2 as well if you want to confirm the search key right before `bl func_02026740`.
  - If `0x023FE000` ever proves dirty, relocate `LOG_BASE` to a known-free `.bss` slot.


