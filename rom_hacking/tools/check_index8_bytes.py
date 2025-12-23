#!/usr/bin/env python3
from pathlib import Path
import struct

data = Path('rom_extract/eba/files/data/seq/SS01_n.seq_').read_bytes()
start = 0x24e + 2

print('Bytes around index 8 in 0x24E:')
print(f'  Index 7: {data[start+7]:02x}')
print(f'  Index 8: {data[start+8]:02x} (v9a mutated this)')
print(f'  Index 9: {data[start+9]:02x}')
print(f'  Index 10: {data[start+10]:02x}')
print(f'  Index 11: {data[start+11]:02x}')
print('  As u16 pairs:')
print(f'    [7-8]: {struct.unpack("<H", data[start+7:start+9])[0]:04x} ({struct.unpack("<H", data[start+7:start+9])[0]})')
print(f'    [8-9]: {struct.unpack("<H", data[start+8:start+10])[0]:04x} ({struct.unpack("<H", data[start+8:start+10])[0]})')
print(f'    [9-10]: {struct.unpack("<H", data[start+9:start+11])[0]:04x} ({struct.unpack("<H", data[start+9:start+11])[0]})')

