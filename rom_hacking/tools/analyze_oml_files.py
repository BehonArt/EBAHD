#!/usr/bin/env python3
"""
Analyze .oml_ files to understand relationship with .seq_ files

.oml_ files are in the same directory and might be related
"""

import sys
from pathlib import Path

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def compare_seq_oml(seq_file: str, oml_file: str):
    """Compare SEQ and OML files for the same song."""
    print("="*60)
    print("SEQ vs OML COMPARISON")
    print("="*60)
    
    seq_data = read_file(seq_file)
    oml_data = read_file(oml_file)
    
    print(f"\nSEQ file: {Path(seq_file).name}")
    print(f"  Size: {len(seq_data):,} bytes")
    
    print(f"\nOML file: {Path(oml_file).name}")
    print(f"  Size: {len(oml_data):,} bytes")
    
    # Check if OML contains SEQ data
    if seq_data in oml_data:
        print("\n[OK] SEQ data found INSIDE OML file!")
        pos = oml_data.find(seq_data)
        print(f"     At offset: {pos:04x}")
    else:
        print("\n[!] SEQ data NOT found in OML file")
        print("    They might be separate formats")
    
    # Check if they share any patterns
    print("\nFirst 32 bytes comparison:")
    print(f"  SEQ: {seq_data[:32].hex()}")
    print(f"  OML: {oml_data[:32].hex()}")
    
    # Check for common substrings
    common_len = 0
    for i in range(min(len(seq_data), len(oml_data))):
        if seq_data[i] == oml_data[i]:
            common_len += 1
        else:
            break
    
    if common_len > 0:
        print(f"\n[OK] Files share first {common_len} bytes")
    else:
        print("\n[!] Files have different headers")


def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_oml_files.py <song_id>")
        print("Example: python analyze_oml_files.py SS01")
        sys.exit(1)
    
    song_id = sys.argv[1]
    base_path = Path("rom_extract/eba/files/data/seq")
    
    seq_file = base_path / f"{song_id}_n.seq_"
    oml_file = base_path / f"{song_id}.oml_"
    
    if not seq_file.exists():
        print(f"Error: SEQ file not found: {seq_file}")
        sys.exit(1)
    
    if not oml_file.exists():
        print(f"Error: OML file not found: {oml_file}")
        sys.exit(1)
    
    compare_seq_oml(str(seq_file), str(oml_file))


if __name__ == '__main__':
    main()

