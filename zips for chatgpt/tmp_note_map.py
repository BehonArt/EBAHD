from pathlib import Path
import struct

def main(limit: int = 30):
    data = Path("rom_extract/eba/files/data/seq/SS01_n.seq_").read_bytes()
    base = struct.unpack("<I", data[0x50:0x54])[0]
    section = data[128:]

    opcode_bytes = (0x00, 0x01, 0x02, 0x10, 0x17, 0x40)
    opcodes = []
    i = 0
    while i < len(section) - 1:
        b = section[i]
        if b in opcode_bytes:
            length = section[i + 1]
            if 0 < length < 128 and i + 2 + length <= len(section):
                opcodes.append((128 + i, b, length, section[i + 2 : i + 2 + length]))
                i += 2 + length
                continue
        i += 1

    notes = []
    t = base
    i = 0
    while i < len(section):
        b = section[i]
        if b in opcode_bytes:
            length = section[i + 1] if i + 1 < len(section) else 0
            if 0 < length < 128 and i + 2 + length <= len(section):
                i += 2 + length
                continue
        if 0 < b < 250:
            t += b
            notes.append((128 + i, t))
        i += 1

    for idx, (off, t) in enumerate(notes[:limit]):
        prev = None
        dist = 10**9
        for o_off, opc, l, d in opcodes:
            end = o_off + 2 + l
            if end <= off and off - end < dist:
                dist = off - end
                prev = (o_off, opc, l, d)
        print(
            f"{idx+1}: note_off=0x{off:04x} t={t} dist={dist} opcode={(hex(prev[1]) if prev else None)} len={(prev[2] if prev else None)} op_off={(hex(prev[0]) if prev else None)}"
        )

if __name__ == "__main__":
    main()

