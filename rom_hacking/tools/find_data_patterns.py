#!/usr/bin/env python3
"""
Find patterns in SEQ data section

Looks for:
- Command bytes (opcodes)
- Variable-length entries
- Repeated structures
"""

import sys
import struct
from pathlib import Path
from collections import Counter

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def analyze_byte_frequency(data: bytes, start: int = 128):
    """Analyze byte frequency in data section."""
    print("\n" + "="*60)
    print("BYTE FREQUENCY ANALYSIS")
    print("="*60)
    
    data_section = data[start:]
    freq = Counter(data_section)
    
    print(f"\nMost common bytes (top 20):")
    for byte_val, count in freq.most_common(20):
        print(f"  0x{byte_val:02x} ({byte_val:3d}): {count:4d} times ({count/len(data_section)*100:.1f}%)")
        if 32 <= byte_val < 127:
            print(f"    ASCII: '{chr(byte_val)}'")


def find_repeating_patterns(data: bytes, start: int = 128, min_length: int = 2, max_length: int = 8):
    """Find repeating byte patterns."""
    print("\n" + "="*60)
    print("REPEATING PATTERN SEARCH")
    print("="*60)
    
    data_section = data[start:]
    patterns = {}
    
    for length in range(min_length, max_length + 1):
        for i in range(len(data_section) - length):
            pattern = data_section[i:i+length]
            pattern_str = pattern.hex()
            
            if pattern_str not in patterns:
                patterns[pattern_str] = []
            patterns[pattern_str].append(start + i)
    
    # Find patterns that appear multiple times
    repeated = {p: locs for p, locs in patterns.items() if len(locs) > 2}
    
    if repeated:
        print(f"\nRepeating patterns (appearing 3+ times):")
        sorted_patterns = sorted(repeated.items(), key=lambda x: len(x[1]), reverse=True)
        for pattern, locations in sorted_patterns[:10]:
            print(f"\n  Pattern: {pattern}")
            print(f"  Appears: {len(locations)} times")
            print(f"  Locations: {locations[:5]}{'...' if len(locations) > 5 else ''}")


def analyze_structure_commands(data: bytes, start: int = 128):
    """Look for command-based structure (opcode + data)."""
    print("\n" + "="*60)
    print("COMMAND-BASED STRUCTURE ANALYSIS")
    print("="*60)
    
    data_section = data[start:]
    i = 0
    
    print("\nFirst 50 bytes as potential commands:")
    while i < min(50, len(data_section)):
        cmd_byte = data_section[i]
        
        # Try to interpret as command + length
        if i + 1 < len(data_section):
            length = data_section[i + 1]
            if 0 < length < 32:  # Reasonable length
                print(f"  Offset {start+i:04x}: CMD=0x{cmd_byte:02x} LEN={length}")
                if i + 2 + length <= len(data_section):
                    data_bytes = data_section[i+2:i+2+length]
                    print(f"    Data: {data_bytes.hex()[:32]}")
                    i += 2 + length
                    continue
        
        # Try to interpret as command + 2-byte length
        if i + 3 < len(data_section):
            length = struct.unpack('<H', data_section[i+1:i+3])[0]
            if 0 < length < 256:  # Reasonable length
                print(f"  Offset {start+i:04x}: CMD=0x{cmd_byte:02x} LEN={length} (16-bit)")
                if i + 3 + length <= len(data_section):
                    data_bytes = data_section[i+3:i+3+length]
                    print(f"    Data: {data_bytes.hex()[:32]}")
                    i += 3 + length
                    continue
        
        i += 1
        if i >= 50:
            break


def find_time_values(data: bytes, start: int = 128):
    """Find all potential time values (uint32 in reasonable range)."""
    print("\n" + "="*60)
    print("TIME VALUE SEARCH")
    print("="*60)
    
    times = []
    for i in range(start, len(data) - 4, 1):  # Check every byte alignment
        time = struct.unpack('<I', data[i:i+4])[0]
        if 0 <= time <= 300000:  # 0-5 minutes in ms
            # Check if it's increasing (likely a note time)
            times.append((i, time))
    
    if times:
        print(f"\nFound {len(times)} potential time values")
        print("First 20:")
        for offset, time in times[:20]:
            print(f"  Offset {offset:04x}: {time} ms ({time/1000:.2f}s)")
        
        # Check if they're in order
        sorted_times = sorted(times, key=lambda x: x[1])
        if sorted_times == times[:len(sorted_times)]:
            print("\n  [OK] Times are in increasing order!")
        else:
            print("\n  [!] Times are NOT in order - might be different structure")


def main():
    if len(sys.argv) < 2:
        print("Usage: python find_data_patterns.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    print("="*60)
    print("DATA PATTERN ANALYSIS")
    print("="*60)
    print(f"\nFile: {file_path}")
    print(f"Size: {len(data):,} bytes")
    
    analyze_byte_frequency(data)
    find_repeating_patterns(data)
    analyze_structure_commands(data)
    find_time_values(data)


if __name__ == '__main__':
    main()

