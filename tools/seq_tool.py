import argparse
import json
import os
import string
from pathlib import Path

import ndspy.lz10


DEFAULT_SRC = Path("rom_extract/eba/files/data/seq")
DEFAULT_OUT = Path("charts/extracted_seq")


def readable_tail(data: bytes, length: int = 64) -> str:
    tail = data[-length:]
    printable = "".join(chr(b) if chr(b) in string.printable and b != 0 else "." for b in tail)
    return printable


def decomp_file(path: Path) -> bytes:
    raw = path.read_bytes()
    return ndspy.lz10.decompress(raw)


def comp_file(data: bytes) -> bytes:
    return ndspy.lz10.compress(data)


def write_outputs(name: str, data: bytes, out_dir: Path):
    bin_dir = out_dir / "bin"
    json_dir = out_dir / "json"
    bin_dir.mkdir(parents=True, exist_ok=True)
    json_dir.mkdir(parents=True, exist_ok=True)

    (bin_dir / name).write_bytes(data)

    words = []
    for i in range(0, len(data), 4):
        chunk = data[i : i + 4]
        if len(chunk) < 4:
            chunk = chunk.ljust(4, b"\x00")
        val = int.from_bytes(chunk, "little", signed=False)
        words.append(f"0x{val:08X}")

    meta = {
        "file": name,
        "decompressed_size": len(data),
        "word_count": len(words),
        "words_le_hex": words,
        "tail_printable": readable_tail(data),
    }
    (json_dir / f"{name}.json").write_text(json.dumps(meta, indent=2))


def extract(src: Path, out: Path, single: str | None):
    paths = sorted(p for p in src.iterdir() if p.suffix == ".seq_")
    if single:
        paths = [src / single]
        if not paths[0].exists():
            raise SystemExit(f"Missing file: {paths[0]}")

    for p in paths:
        data = decomp_file(p)
        write_outputs(p.name, data, out)
        print(f"[extract] {p.name}: {len(data)} bytes -> {out}")


def pack(src_bin: Path, dest: Path, single: str | None):
    dest.mkdir(parents=True, exist_ok=True)
    bins = sorted(p for p in src_bin.iterdir() if p.is_file() and p.suffix in {".seq_", ".bin", ".raw"})
    if single:
        bins = [src_bin / single]
        if not bins[0].exists():
            raise SystemExit(f"Missing bin: {bins[0]}")
    for b in bins:
        data = b.read_bytes()
        comp = comp_file(data)
        out_name = b.name if b.suffix == ".seq_" else b.name.rsplit(".", 1)[0] + ".seq_"
        (dest / out_name).write_bytes(comp)
        print(f"[pack] {b.name}: {len(data)} -> {len(comp)} bytes -> {dest/out_name}")


def main():
    ap = argparse.ArgumentParser(description="EBA seq_ extractor/packer (LZ10).")
    ap.add_argument("command", choices=["extract", "pack"])
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC, help="Source directory")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output directory for extract")
    ap.add_argument("--src-bin", type=Path, default=DEFAULT_OUT / "bin", help="Source bin dir for pack")
    ap.add_argument("--dest", type=Path, default=DEFAULT_SRC, help="Destination for packed seq_ files")
    ap.add_argument("--single", help="Operate on a single file name")
    args = ap.parse_args()

    if args.command == "extract":
        extract(args.src, args.out, args.single)
    elif args.command == "pack":
        pack(args.src_bin, args.dest, args.single)


if __name__ == "__main__":
    main()

