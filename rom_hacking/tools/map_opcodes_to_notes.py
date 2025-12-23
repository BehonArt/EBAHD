#!/usr/bin/env python3
"""
Map opcodes to note types and structures

Tries to understand what each opcode does
"""

import sys
import struct
from pathlib import Path
from collections import defaultdict

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def find_opcode_patterns(data: bytes, start: int = 128):
    """Find and categorize opcode patterns."""
    print("="*60)
    print("OPCODE MAPPING")
    print("="*60)
    
    data_section = data[start:]
    opcodes = defaultdict(list)
    
    # Try to find opcodes with their data
    i = 0
    while i < len(data_section) - 1:
        byte = data_section[i]
        
        # Common opcode candidates
        if byte in [0x00, 0x01, 0x02, 0x10, 0x17, 0x40]:
            # Try to find data length
            if i + 1 < len(data_section):
                possible_len = data_section[i + 1]
                
                # Check if length is reasonable
                if 0 < possible_len < 64:
                    if i + 2 + possible_len <= len(data_section):
                        opcode_data = data_section[i+2:i+2+possible_len]
                        
                        opcodes[byte].append({
                            'offset': start + i,
                            'length': possible_len,
                            'data': opcode_data,
                            'full': data_section[i:i+2+possible_len]
                        })
                        
                        i += 2 + possible_len
                        continue
        
        i += 1
        if i > start + 1000:  # Limit search
            break
    
    # Analyze each opcode
    print(f"\nFound {sum(len(v) for v in opcodes.values())} opcode occurrences")
    
    for opcode in sorted(opcodes.keys()):
        entries = opcodes[opcode]
        print(f"\n{'='*60}")
        print(f"Opcode 0x{opcode:02x}: {len(entries)} occurrences")
        print(f"{'='*60}")
        
        # Analyze data patterns
        lengths = [e['length'] for e in entries]
        unique_lengths = set(lengths)
        print(f"  Lengths: {sorted(unique_lengths)}")
        print(f"  Most common length: {max(set(lengths), key=lengths.count)}")
        
        # Show first few entries
        print(f"\n  First 5 entries:")
        for i, entry in enumerate(entries[:5], 1):
            print(f"\n    Entry {i} (offset {entry['offset']:04x}):")
            print(f"      Length: {entry['length']}")
            print(f"      Data: {entry['data'].hex()}")
            
            # Try to interpret
            if entry['length'] >= 4:
                val = struct.unpack('<I', entry['data'][:4])[0]
                if 0 <= val <= 300000:
                    print(f"      Possible time: {val}ms")
            
            if entry['length'] >= 8:
                x = struct.unpack('<H', entry['data'][4:6])[0]
                y = struct.unpack('<H', entry['data'][6:8])[0]
                if 0 <= x <= 256 and 0 <= y <= 192:
                    print(f"      Possible coords: ({x}, {y})")
            
            # Check for patterns
            if entry['length'] >= 2:
                first_bytes = entry['data'][:min(8, entry['length'])]
                print(f"      First bytes: {first_bytes.hex()}")
    
    return opcodes


def compare_opcodes_across_files(opcodes_dict: dict, file_paths: list):
    """Compare opcode usage across multiple files."""
    print("\n" + "="*60)
    print("OPCODE COMPARISON ACROSS FILES")
    print("="*60)
    
    all_opcodes = set()
    for opcodes in opcodes_dict.values():
        all_opcodes.update(opcodes.keys())
    
    print(f"\nOpcode frequency across files:")
    for opcode in sorted(all_opcodes):
        counts = [len(opcodes.get(opcode, [])) for opcodes in opcodes_dict.values()]
        print(f"  0x{opcode:02x}: {counts} (avg: {sum(counts)/len(counts):.1f})")


def main():
    if len(sys.argv) < 2:
        print("Usage: python map_opcodes_to_notes.py <seq_file1> [seq_file2] ...")
        print("Example: python map_opcodes_to_notes.py SS01_n.seq_ SS02_n.seq_")
        sys.exit(1)
    
    base_path = Path("rom_extract/eba/files/data/seq")
    opcodes_dict = {}
    
    for arg in sys.argv[1:]:
        file_path = base_path / arg
        if not file_path.exists():
            print(f"Warning: File not found: {file_path}")
            continue
        
        print(f"\n{'='*60}")
        print(f"Analyzing: {file_path.name}")
        print(f"{'='*60}")
        
        data = read_file(str(file_path))
        opcodes = find_opcode_patterns(data)
        opcodes_dict[file_path.name] = opcodes
    
    if len(opcodes_dict) > 1:
        compare_opcodes_across_files(opcodes_dict, list(opcodes_dict.keys()))


if __name__ == '__main__':
    main()

