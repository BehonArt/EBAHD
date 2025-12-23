#!/usr/bin/env python3
"""
Compare SEQ files across difficulties for the same song

This helps identify what changes between difficulties
"""

import sys
import struct
from pathlib import Path

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def compare_headers(files: dict):
    """Compare headers across difficulties."""
    print("="*60)
    print("HEADER COMPARISON")
    print("="*60)
    
    headers = {}
    for diff, path in files.items():
        data = read_file(path)
        headers[diff] = data[:128]
    
    # Compare byte by byte
    print("\nHeader differences:")
    for i in range(128):
        values = {diff: headers[diff][i] for diff in headers.keys()}
        unique_values = set(values.values())
        if len(unique_values) > 1:
            print(f"  Offset {i:02x}: {values}")
            if i >= 20:  # Show first 20 differences
                break


def compare_sizes(files: dict):
    """Compare file sizes."""
    print("\n" + "="*60)
    print("FILE SIZE COMPARISON")
    print("="*60)
    
    for diff, path in files.items():
        size = len(read_file(path))
        print(f"  {diff}: {size:,} bytes ({size/1024:.2f} KB)")


def find_bpm_all(files: dict):
    """Find BPM in all difficulty files."""
    print("\n" + "="*60)
    print("BPM LOCATION COMPARISON")
    print("="*60)
    
    for diff, path in files.items():
        data = read_file(path)
        # Search for 108 as int16
        bpm_le = struct.pack('<H', 108)
        bpm_be = struct.pack('>H', 108)
        
        pos_le = data.find(bpm_le)
        pos_be = data.find(bpm_be)
        
        print(f"\n  {diff}:")
        if pos_le != -1:
            print(f"    BPM (LE) at offset {pos_le:04x}")
        if pos_be != -1:
            print(f"    BPM (BE) at offset {pos_be:04x}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python compare_difficulties.py <song_id>")
        print("Example: python compare_difficulties.py SS01")
        sys.exit(1)
    
    song_id = sys.argv[1]
    base_path = Path("rom_extract/eba/files/data/seq")
    
    # Find all difficulty files for this song
    files = {}
    for suffix in ['_e.seq_', '_n.seq_', '_h.seq_', '_x.seq_']:
        file_path = base_path / f"{song_id}{suffix}"
        if file_path.exists():
            diff_name = suffix[1:2].upper()  # e->E, n->N, etc.
            files[diff_name] = str(file_path)
    
    if not files:
        print(f"Error: No SEQ files found for {song_id}")
        sys.exit(1)
    
    print("="*60)
    print(f"DIFFICULTY COMPARISON: {song_id}")
    print("="*60)
    print(f"\nFound {len(files)} difficulty files:")
    for diff, path in files.items():
        print(f"  {diff}: {Path(path).name}")
    
    compare_sizes(files)
    compare_headers(files)
    find_bpm_all(files)


if __name__ == '__main__':
    main()

