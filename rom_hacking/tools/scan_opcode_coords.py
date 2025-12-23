#!/usr/bin/env python3
"""
Scan opcode payloads for coordinate-like u16 pairs (0-255, 0-192)
"""
from pathlib import Path


def scan_payload(data: bytes, op_off: int):
    l = data[op_off + 1]
    payload = data[op_off + 2 : op_off + 2 + l]
    coords = []
    for i in range(len(payload) - 3):
        x = int.from_bytes(payload[i : i + 2], "little")
        y = int.from_bytes(payload[i + 2 : i + 4], "little")
        if 0 <= x <= 255 and 0 <= y <= 192:
            coords.append((i, x, y))
    return payload, coords


def main():
    seq_path = Path("rom_extract/eba/files/data/seq/SS01_n.seq_")
    data = seq_path.read_bytes()
    op_offsets = [0x81, 0x112, 0x164, 0x190, 0x1F8, 0x24E]

    for off in op_offsets:
        payload, coords = scan_payload(data, off)
        print(f"opcode @ {hex(off)} len={len(payload)} coords_found={len(coords)}")
        print("payload head:", payload[:32].hex(" "))
        print("first coords:", coords[:10])
        print()


if __name__ == "__main__":
    main()

