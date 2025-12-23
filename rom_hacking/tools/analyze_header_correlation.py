#!/usr/bin/env python3
"""
Analyze correlation between header values and file/data sizes

Tries to identify what header values represent
"""

import sys
import struct
from pathlib import Path
from typing import Dict, List

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def analyze_header_correlation(files: List[str]):
    """Analyze header values across multiple files."""
    print("="*60)
    print("HEADER VALUE CORRELATION ANALYSIS")
    print("="*60)
    
    data_points = []
    
    for file_path in files:
        data = read_file(file_path)
        file_size = len(data)
        data_size = file_size - 128  # Subtract header
        
        # Extract header values
        header = data[:128]
        val_00 = struct.unpack('<I', header[0:4])[0]
        val_04 = struct.unpack('<I', header[4:8])[0]
        val_40 = struct.unpack('<I', header[0x40:0x44])[0]
        val_50 = struct.unpack('<I', header[0x50:0x54])[0]
        
        data_points.append({
            'file': Path(file_path).name,
            'file_size': file_size,
            'data_size': data_size,
            'val_00': val_00,
            'val_04': val_04,
            'val_40': val_40,
            'val_50': val_50,
        })
    
    # Print table
    print(f"\n{'File':<20} {'File Size':<12} {'Data Size':<12} {'0x00':<12} {'0x04':<12} {'0x40':<12} {'0x50':<12}")
    print("-" * 100)
    for dp in data_points:
        print(f"{dp['file']:<20} {dp['file_size']:<12} {dp['data_size']:<12} {dp['val_00']:<12} {dp['val_04']:<12} {dp['val_40']:<12} {dp['val_50']:<12}")
    
    # Check correlations
    print("\n" + "="*60)
    print("CORRELATION ANALYSIS")
    print("="*60)
    
    # Check if val_00 correlates with file size or data size
    print("\nOffset 0x00 vs File/Data sizes:")
    for dp in data_points:
        ratio_file = dp['val_00'] / dp['file_size'] if dp['file_size'] > 0 else 0
        ratio_data = dp['val_00'] / dp['data_size'] if dp['data_size'] > 0 else 0
        print(f"  {dp['file']}: val_00/file={ratio_file:.2f}, val_00/data={ratio_data:.2f}")
    
    # Check if val_04 is constant
    val_04_values = set(dp['val_04'] for dp in data_points)
    if len(val_04_values) == 1:
        print(f"\n[OK] Offset 0x04 is CONSTANT: {val_04_values.pop()}")
        print("     Likely: Version, magic number, or format identifier")
    
    # Check val_50 (timing)
    print(f"\nOffset 0x50 (timing values):")
    for dp in data_points:
        if dp['val_50'] < 100000:  # Reasonable timing
            print(f"  {dp['file']}: {dp['val_50']} ms ({dp['val_50']/1000:.2f}s)")
        else:
            print(f"  {dp['file']}: {dp['val_50']} (unlikely timing)")


def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_header_correlation.py <file1> [file2] [file3] ...")
        print("Example: python analyze_header_correlation.py SS01_e.seq_ SS01_n.seq_ SS01_h.seq_")
        sys.exit(1)
    
    base_path = Path("rom_extract/eba/files/data/seq")
    files = []
    
    for arg in sys.argv[1:]:
        file_path = base_path / arg
        if file_path.exists():
            files.append(str(file_path))
        else:
            print(f"Warning: File not found: {file_path}")
    
    if not files:
        print("Error: No valid files found")
        sys.exit(1)
    
    analyze_header_correlation(files)


if __name__ == '__main__':
    main()

