#!/usr/bin/env python3
"""
Compare first opcode and header slices across difficulties for SS01
"""

from pathlib import Path


def main():
    songs = ["SS01_e.seq_", "SS01_n.seq_", "SS01_h.seq_", "SS01_x.seq_"]
    base = Path("rom_extract/eba/files/data/seq")
    opcode_bytes = (0x00, 0x01, 0x02, 0x10, 0x17, 0x40)

    for s in songs:
        data = (base / s).read_bytes()
        header = data[:0x80]
        sec = data[0x80:0xC0]
        print(f"\n{s} size={len(data)}")
        print("header[0x00:0x10]:", header[:0x10].hex(" "))
        print("header[0x40:0x54]:", header[0x40:0x54].hex(" "))
        print("data[0x80:0x90]:", sec[:0x10].hex(" "))

        # find first opcode
        i = 0
        found = False
        while i < len(sec) - 1 and not found:
            b = sec[i]
            if b in opcode_bytes:
                l = sec[i + 1]
                if 0 < l < 128 and i + 2 + l <= len(sec):
                    print(
                        f"first opcode {hex(b)} len {l} at {hex(0x80 + i)} data:",
                        sec[i + 2 : i + 2 + l].hex(" "),
                    )
                    found = True
                    break
            i += 1


if __name__ == "__main__":
    main()

