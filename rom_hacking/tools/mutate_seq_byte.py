#!/usr/bin/env python3
"""
Mutate one byte in a SEQ opcode payload and write out the modified file.

Usage:
  python mutate_seq_byte.py --seq rom_extract/eba/files/data/seq/SS01_n.seq_ \
    --op-offset 0x190 --payload-index 10 --mode xor --value 0x01 \
    --out rom_hacking/charts/SS01_n_mut.seq_

Modes:
  xor : byte ^= value
  add : byte = (byte + value) & 0xFF
"""

import argparse
from pathlib import Path


def parse_int(s: str) -> int:
    if s.lower().startswith("0x"):
        return int(s, 16)
    return int(s)


def mutate(seq_path: Path, op_offset: int, payload_index: int, mode: str, value: int, out_path: Path):
    data = bytearray(seq_path.read_bytes())
    op = data[op_offset]
    length = data[op_offset + 1]
    payload_start = op_offset + 2
    if payload_index < 0 or payload_index >= length:
        raise ValueError(f"payload-index {payload_index} out of range (len {length})")
    b = data[payload_start + payload_index]
    if mode == "xor":
        b ^= value
    elif mode == "add":
        b = (b + value) & 0xFF
    else:
        raise ValueError("mode must be xor or add")
    data[payload_start + payload_index] = b
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    return op, length, b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seq", required=True, help="input seq file")
    ap.add_argument("--op-offset", required=True, type=parse_int, help="opcode offset (hex or dec)")
    ap.add_argument("--payload-index", required=True, type=parse_int, help="index within payload (0-based)")
    ap.add_argument("--mode", choices=["xor", "add"], default="xor")
    ap.add_argument("--value", required=True, type=parse_int, help="value to xor/add")
    ap.add_argument("--out", required=True, help="output seq path")
    args = ap.parse_args()

    op, length, new_byte = mutate(
        Path(args.seq),
        args.op_offset,
        args.payload_index,
        args.mode,
        args.value,
        Path(args.out),
    )
    print(f"Mutated opcode {hex(op)} at {hex(args.op_offset)} payload index {args.payload_index}, new byte={hex(new_byte)} (payload len {length})")


if __name__ == "__main__":
    main()

