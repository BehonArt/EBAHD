import struct
from pathlib import Path

from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM, KS_MODE_LITTLE_ENDIAN


BASE_ADDR = 0x02000000
LOG_BASE = 0x023FE000
MAGIC_LOG1 = 0x4C4F4731
CAVE_ADDR = 0x020B1600

HOOK_PRE1 = 0x020267E8
HOOK_PRE1_RET = 0x020267EC
HOOK_PRE2 = 0x020267F4
HOOK_PRE2_RET = 0x020267F8
HOOK_POST = 0x020267FC
HOOK_POST_RET = 0x02026800

SRC_PATH = Path("rom_extract/eba/arm9/arm9.bin")
OUT_PATH = Path("rom_extract/eba/arm9/arm9_patched.bin")


def assemble_cave():
    ks = Ks(KS_ARCH_ARM, KS_MODE_ARM | KS_MODE_LITTLE_ENDIAN)

    pre1_addr = CAVE_ADDR
    pre1_asm = f"""
        .syntax unified
        .arm
        stmdb sp!, {{r0,r3,r4,r5,r12,lr}}
        movw r12, #{LOG_BASE & 0xFFFF}
        movt r12, #{LOG_BASE >> 16}
        movw r2, #{MAGIC_LOG1 & 0xFFFF}
        movt r2, #{MAGIC_LOG1 >> 16}
        str   r2, [r12, #0x00]
        str   r4, [r12, #0x04]
        str   r9, [r12, #0x08]
        str   r0, [r12, #0x0C]
        str   r1, [r12, #0x10]
        str   r5, [r12, #0x14]
        ldmia sp!, {{r0,r3,r4,r5,r12,lr}}
        smull r2, r1, r3, r5
        b {HOOK_PRE1_RET}
    """
    pre1_bytes, _ = ks.asm(pre1_asm, pre1_addr)

    pre2_addr = pre1_addr + len(pre1_bytes)
    pre2_asm = f"""
        .syntax unified
        .arm
        stmdb sp!, {{r0,r2,r3,r12,lr}}
        add   r1, r3, r1, asr #1
        movw r12, #{LOG_BASE & 0xFFFF}
        movt r12, #{LOG_BASE >> 16}
        str   r1, [r12, #0x18]
        ldmia sp!, {{r0,r2,r3,r12,lr}}
        b {HOOK_PRE2_RET}
    """
    pre2_bytes, _ = ks.asm(pre2_asm, pre2_addr)

    post_addr = pre2_addr + len(pre2_bytes)
    post_asm = f"""
        .syntax unified
        .arm
        stmdb sp!, {{r1,r2,r3,r12,lr}}
        movw r12, #{LOG_BASE & 0xFFFF}
        movt r12, #{LOG_BASE >> 16}
        str   r0, [r12, #0x1C]
        cmp   r0, #0
        beq   skip_entry
        ldr   r1, [r0, #0x0]
        ldr   r2, [r0, #0x4]
        ldr   r3, [r0, #0x8]
        str   r1, [r12, #0x20]
        str   r2, [r12, #0x24]
        str   r3, [r12, #0x28]
    skip_entry:
        ldmia sp!, {{r1,r2,r3,r12,lr}}
        cmp   r0, #0
        b {HOOK_POST_RET}
    """
    post_bytes, _ = ks.asm(post_asm, post_addr)

    cave_bytes = bytes(pre1_bytes + pre2_bytes + post_bytes)
    return cave_bytes, pre1_addr, pre2_addr, post_addr


def bl_instruction(src_addr: int, dst_addr: int) -> bytes:
    offset = (dst_addr - (src_addr + 8)) >> 2
    word = 0xEB000000 | (offset & 0x00FFFFFF)
    return struct.pack("<I", word)


def main():
    if not SRC_PATH.exists():
        raise SystemExit(f"Missing source binary: {SRC_PATH}")

    data = bytearray(SRC_PATH.read_bytes())
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    cave_bytes, pre1_addr, pre2_addr, post_addr = assemble_cave()
    cave_off = CAVE_ADDR - BASE_ADDR
    if cave_off < 0 or cave_off + len(cave_bytes) > len(data):
        raise SystemExit("Cave does not fit in arm9.bin")
    data[cave_off : cave_off + len(cave_bytes)] = cave_bytes

    bl_pre1 = bl_instruction(HOOK_PRE1, pre1_addr)
    bl_pre2 = bl_instruction(HOOK_PRE2, pre2_addr)
    bl_post = bl_instruction(HOOK_POST, post_addr)

    for hook_addr, instr in [
        (HOOK_PRE1, bl_pre1),
        (HOOK_PRE2, bl_pre2),
        (HOOK_POST, bl_post),
    ]:
        off = hook_addr - BASE_ADDR
        data[off : off + 4] = instr

    OUT_PATH.write_bytes(data)
    print(f"Patched written to {OUT_PATH} ({len(data)} bytes)")
    print(f"Cave bytes: {len(cave_bytes)} @ {hex(CAVE_ADDR)}")
    print(f"Pre1 @ {hex(pre1_addr)}, Pre2 @ {hex(pre2_addr)}, Post @ {hex(post_addr)}")


if __name__ == "__main__":
    main()

