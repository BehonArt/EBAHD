#!/usr/bin/env python3
"""
Systematic analysis of SEQ data section

Tries multiple interpretation methods to find structure
"""

import sys
import struct
from pathlib import Path
from typing import List, Tuple

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def try_delta_encoding(data: bytes, start: int = 128):
    """Try to decode as delta-encoded times."""
    print("="*60)
    print("DELTA-ENCODED TIME ANALYSIS")
    print("="*60)
    
    data_section = data[start:]
    times = []
    base_time = 0
    
    # Try different interpretations
    for i in range(0, len(data_section) - 4, 2):  # Try every 2-byte alignment
        # Try as uint16 delta
        delta = struct.unpack('<H', data_section[i:i+2])[0]
        if 0 < delta < 10000:  # Reasonable delta (0-10 seconds)
            time = base_time + delta
            if 0 <= time <= 300000:  # Total time reasonable
                times.append((start + i, time, delta))
                base_time = time
                if len(times) >= 100:  # Stop after 100 valid times
                    break
    
    if times:
        print(f"\n[OK] Found {len(times)} potential delta-encoded times")
        print("First 10:")
        for offset, time, delta in times[:10]:
            print(f"  Offset {offset:04x}: Time={time}ms, Delta={delta}ms")
        return True
    else:
        print("\n[!] No delta-encoded pattern found")
        return False


def try_relative_coordinates(data: bytes, start: int = 128):
    """Try to find coordinate patterns."""
    print("\n" + "="*60)
    print("COORDINATE PATTERN ANALYSIS")
    print("="*60)
    
    data_section = data[start:]
    coords = []
    
    # Look for coordinate pairs
    for i in range(0, len(data_section) - 4, 1):
        x = struct.unpack('<H', data_section[i:i+2])[0]
        y = struct.unpack('<H', data_section[i+2:i+4])[0]
        
        if 0 <= x <= 256 and 0 <= y <= 192:
            coords.append((start + i, x, y))
            if len(coords) >= 50:
                break
    
    if coords:
        print(f"\n[OK] Found {len(coords)} valid coordinate pairs")
        print("First 10:")
        for offset, x, y in coords[:10]:
            print(f"  Offset {offset:04x}: ({x}, {y})")
        
        # Check if coordinates form patterns
        x_vals = [x for _, x, _ in coords]
        y_vals = [y for _, _, y in coords]
        print(f"\nCoordinate ranges:")
        print(f"  X: {min(x_vals)} - {max(x_vals)}")
        print(f"  Y: {min(y_vals)} - {max(y_vals)}")
        return True
    else:
        print("\n[!] No valid coordinate pairs found")
        return False


def try_opcode_interpretation(data: bytes, start: int = 128):
    """Try to interpret as opcodes with specific meanings."""
    print("\n" + "="*60)
    print("OPCODE INTERPRETATION")
    print("="*60)
    
    data_section = data[start:]
    i = 0
    opcodes = {}
    
    # Common opcodes we've seen
    common_opcodes = [0x00, 0x01, 0x02, 0x10, 0x17, 0x40]
    
    while i < len(data_section) - 1:
        opcode = data_section[i]
        
        if opcode in common_opcodes:
            if opcode not in opcodes:
                opcodes[opcode] = []
            
            # Try to find data length
            if i + 1 < len(data_section):
                possible_len = data_section[i + 1]
                if 0 < possible_len < 64:
                    opcodes[opcode].append({
                        'offset': start + i,
                        'length': possible_len,
                        'data': data_section[i+2:i+2+possible_len] if i+2+possible_len <= len(data_section) else b''
                    })
                    i += 2 + possible_len
                    continue
        
        i += 1
        if i > start + 500:  # Limit search
            break
    
    if opcodes:
        print(f"\n[OK] Found opcodes with data:")
        for opcode, entries in sorted(opcodes.items()):
            print(f"\n  Opcode 0x{opcode:02x}: {len(entries)} occurrences")
            if entries:
                print(f"    First entry at offset {entries[0]['offset']:04x}")
                print(f"    Data: {entries[0]['data'].hex()[:32]}")
        return True
    else:
        print("\n[!] No clear opcode pattern found")
        return False


def analyze_structure_hints(data: bytes, start: int = 128):
    """Look for structural hints."""
    print("\n" + "="*60)
    print("STRUCTURAL HINTS")
    print("="*60)
    
    data_section = data[start:]
    
    # Look for repeating byte sequences that might be separators
    separators = []
    for i in range(len(data_section) - 4):
        pattern = data_section[i:i+4]
        count = data_section.count(pattern)
        if count > 5:  # Appears multiple times
            separators.append((i, pattern.hex(), count))
    
    if separators:
        print(f"\n[OK] Found {len(separators)} potential separator patterns:")
        for offset, pattern, count in separators[:10]:
            print(f"  Offset {offset:04x}: {pattern} (appears {count} times)")
    
    # Look for alignment patterns (entries might be aligned)
    alignments = {}
    for i in range(start, len(data), 1):
        alignment = i % 4
        alignments[alignment] = alignments.get(alignment, 0) + 1
    
    print(f"\nByte alignment distribution:")
    for align, count in sorted(alignments.items()):
        print(f"  Offset % 4 = {align}: {count} bytes")


def main():
    if len(sys.argv) < 2:
        print("Usage: python systematic_data_analysis.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    print("="*60)
    print("SYSTEMATIC DATA SECTION ANALYSIS")
    print("="*60)
    print(f"\nFile: {file_path}")
    print(f"Size: {len(data)} bytes")
    print(f"Data section: {len(data) - 128} bytes (offset 0x80+)")
    
    try_delta_encoding(data)
    try_relative_coordinates(data)
    try_opcode_interpretation(data)
    analyze_structure_hints(data)


if __name__ == '__main__':
    main()

