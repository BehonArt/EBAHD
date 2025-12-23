#!/usr/bin/env python3
"""
SEQ File Hex Analyzer

Analyzes .seq_ files to understand chart format structure.
Compares multiple files to identify patterns.

Usage:
    python analyze_seq_hex.py "rom_extract/eba/files/data/seq/SS01_n.seq_"
    python analyze_seq_hex.py --compare "rom_extract/eba/files/data/seq/SS01_n.seq_" "rom_extract/eba/files/data/seq/SS02_n.seq_"
"""

import sys
import struct
from pathlib import Path
from typing import List, Tuple, Optional

# DS screen dimensions
DS_SCREEN_WIDTH = 256
DS_SCREEN_HEIGHT = 192


def read_file(file_path: str) -> bytes:
    """Read SEQ file."""
    with open(file_path, 'rb') as f:
        return f.read()


def hex_dump(data: bytes, offset: int = 0, length: int = 256, show_ascii: bool = True):
    """Print hex dump of data."""
    print(f"\n=== Hex Dump (offset {offset}, length {length}) ===")
    
    end = min(offset + length, len(data))
    chunk = data[offset:end]
    
    for i in range(0, len(chunk), 16):
        hex_bytes = ' '.join(f'{b:02x}' for b in chunk[i:i+16])
        if show_ascii:
            ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk[i:i+16])
            print(f"{offset+i:08x}: {hex_bytes:<48} {ascii_str}")
        else:
            print(f"{offset+i:08x}: {hex_bytes}")


def analyze_header(data: bytes):
    """Analyze file header (first 128 bytes)."""
    print("\n" + "="*60)
    print("HEADER ANALYSIS")
    print("="*60)
    
    if len(data) < 16:
        print("File too small for header analysis")
        return
    
    # First 4 bytes as various types
    print("\nFirst 4 bytes as different types:")
    print(f"  uint32 (LE): {struct.unpack('<I', data[:4])[0]} (0x{struct.unpack('<I', data[:4])[0]:08x})")
    print(f"  uint32 (BE): {struct.unpack('>I', data[:4])[0]} (0x{struct.unpack('>I', data[:4])[0]:08x})")
    print(f"  float (LE):  {struct.unpack('<f', data[:4])[0]}")
    print(f"  float (BE):  {struct.unpack('>f', data[:4])[0]}")
    
    # Check if first 4 bytes might be file size
    file_size_le = struct.unpack('<I', data[:4])[0]
    if file_size_le == len(data) or file_size_le == len(data) - 4:
        print(f"\n⚠️  First 4 bytes might be file size: {file_size_le} bytes")
    
    # Look for patterns in first 16 bytes
    print("\nFirst 16 bytes breakdown:")
    for i in range(0, min(16, len(data)), 4):
        val = struct.unpack('<I', data[i:i+4])[0]
        print(f"  Offset {i:02x}: 0x{val:08x} ({val})")
    
    # Hex dump of header
    hex_dump(data, 0, 128)


def find_potential_note_entries(data: bytes) -> List[Tuple[int, dict]]:
    """Try to identify potential note entry structures."""
    print("\n" + "="*60)
    print("POTENTIAL NOTE ENTRIES")
    print("="*60)
    
    candidates = []
    
    # Common note entry sizes to try
    entry_sizes = [4, 6, 8, 10, 12, 16, 20, 24]
    
    # Skip header (first 128 bytes)
    data_start = 128
    remaining = len(data) - data_start
    
    for entry_size in entry_sizes:
        if remaining % entry_size == 0:
            count = remaining // entry_size
            if 1 <= count <= 10000:  # Reasonable note count
                print(f"\n[!] Possible entry size: {entry_size} bytes")
                print(f"    Would give {count} entries")
                print(f"    Starting at offset {data_start}")
                
                # Analyze first few entries
                print(f"    First 3 entries:")
                for i in range(min(3, count)):
                    offset = data_start + (i * entry_size)
                    entry = data[offset:offset+entry_size]
                    print(f"      Entry {i} (offset {offset:04x}): {entry.hex()}")
                    
                    # Try to interpret as common structures
                    if entry_size >= 4:
                        time = struct.unpack('<I', entry[:4])[0]
                        if 0 <= time <= 300000:  # Reasonable timing (0-5 min in ms)
                            print(f"        Possible time: {time} ms ({time/1000:.2f}s)")
                    
                    if entry_size >= 8:
                        x = struct.unpack('<H', entry[4:6])[0]
                        y = struct.unpack('<H', entry[6:8])[0]
                        if 0 <= x <= DS_SCREEN_WIDTH and 0 <= y <= DS_SCREEN_HEIGHT:
                            print(f"        Possible coords: ({x}, {y})")
                
                candidates.append((entry_size, count, data_start))
    
    return candidates


def search_for_timing_patterns(data: bytes):
    """Search for timing-related patterns."""
    print("\n" + "="*60)
    print("TIMING PATTERN SEARCH")
    print("="*60)
    
    # Look for increasing time values (notes should be in chronological order)
    # Try different entry sizes
    for entry_size in [8, 12, 16, 20]:
        if len(data) < 128 + (entry_size * 2):
            continue
        
        print(f"\nTrying entry size {entry_size} bytes:")
        times = []
        for i in range(128, len(data) - entry_size, entry_size):
            if i + 4 <= len(data):
                time = struct.unpack('<I', data[i:i+4])[0]
                if 0 <= time <= 300000:  # Reasonable timing
                    times.append((i, time))
        
        if len(times) >= 2:
            # Check if times are increasing
            increasing = all(times[j][1] <= times[j+1][1] for j in range(len(times)-1))
            if increasing:
                print(f"  [OK] Found {len(times)} potential notes with increasing times!")
                print(f"  First few: {[(offset, time) for offset, time in times[:5]]}")
                print(f"  Last few: {[(offset, time) for offset, time in times[-5:]]}")
                return entry_size
    
    return None


def compare_files(file1_path: str, file2_path: str):
    """Compare two SEQ files to find differences."""
    print("\n" + "="*60)
    print("FILE COMPARISON")
    print("="*60)
    
    data1 = read_file(file1_path)
    data2 = read_file(file2_path)
    
    print(f"\nFile 1: {Path(file1_path).name} ({len(data1)} bytes)")
    print(f"File 2: {Path(file2_path).name} ({len(data2)} bytes)")
    
    # Compare headers
    header_size = min(128, len(data1), len(data2))
    if data1[:header_size] == data2[:header_size]:
        print(f"\n✅ Headers are IDENTICAL (first {header_size} bytes)")
    else:
        print(f"\n[!] Headers DIFFER (first {header_size} bytes)")
        print("Differences:")
        for i in range(header_size):
            if data1[i] != data2[i]:
                print(f"  Offset {i:02x}: {data1[i]:02x} vs {data2[i]:02x}")
                if i < header_size - 3:
                    break
    
    # Find first difference after header
    first_diff = None
    for i in range(header_size, min(len(data1), len(data2))):
        if data1[i] != data2[i]:
            first_diff = i
            break
    
    if first_diff:
        print(f"\nFirst difference after header at offset {first_diff:04x}")
        print(f"File 1: {data1[first_diff:first_diff+16].hex()}")
        print(f"File 2: {data2[first_diff:first_diff+16].hex()}")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python analyze_seq_hex.py <seq_file>")
        print("  python analyze_seq_hex.py --compare <file1> <file2>")
        print("\nExample:")
        print('  python analyze_seq_hex.py "rom_extract/eba/files/data/seq/SS01_n.seq_"')
        sys.exit(1)
    
    if sys.argv[1] == "--compare":
        if len(sys.argv) < 4:
            print("Error: --compare requires two file paths")
            sys.exit(1)
        compare_files(sys.argv[2], sys.argv[3])
        return
    
    file_path = sys.argv[1]
    
    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    
    print("="*60)
    print("SEQ FILE HEX ANALYZER")
    print("="*60)
    print(f"\nFile: {file_path}")
    
    data = read_file(file_path)
    print(f"Size: {len(data):,} bytes ({len(data) / 1024:.2f} KB)")
    
    # Analyze
    analyze_header(data)
    candidates = find_potential_note_entries(data)
    entry_size = search_for_timing_patterns(data)
    
    # Full hex dump
    print("\n" + "="*60)
    print("FULL FILE HEX DUMP")
    print("="*60)
    hex_dump(data, 0, min(512, len(data)))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"File size: {len(data)} bytes")
    print(f"Potential entry sizes found: {len(candidates)}")
    if entry_size:
        print(f"Most likely entry size: {entry_size} bytes")
    
    print("\nNext steps for HxD:")
    print("1. Open this file in HxD")
    print("2. Look for repeating patterns starting around offset 0x80 (128)")
    print("3. Compare with SS02_n.seq_ side-by-side")
    print("4. Search for known values (BPM, timing, coordinates)")


if __name__ == '__main__':
    main()

