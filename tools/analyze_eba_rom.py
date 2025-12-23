#!/usr/bin/env python3
"""
EBA ROM Analysis Tool

This script helps analyze the Elite Beat Agents ROM to find:
- Chart data locations
- Timing constants
- Audio file locations
- File structure

Usage:
    python analyze_eba_rom.py "reference/roms/Elite Beat Agents.nds"
"""

import sys
import os
import struct
from pathlib import Path
from typing import List, Tuple, Optional

# Known values to search for
KNOWN_BPM_VALUES = [
    108.0,  # Walkie Talkie Man
    120.0,  # I Was Born to Love You
    140.0,  # Sk8er Boi
    130.0,  # Makes No Difference
]

KNOWN_TIMING_VALUES = [
    50,   # Possible Perfect window (ms)
    100,  # Possible Great window (ms)
    150,  # Possible Good window (ms)
    300,  # Perfect score
]

KNOWN_APPROACH_TIMES = [
    1000.0,  # Base approach time (ms)
    1150.0,  # Your current value
    500.0,   # Min approach time
    2000.0,  # Max approach time
]


def read_rom_file(rom_path: str) -> bytes:
    """Read ROM file into memory."""
    print(f"Reading ROM: {rom_path}")
    with open(rom_path, 'rb') as f:
        data = f.read()
    print(f"ROM size: {len(data):,} bytes ({len(data) / 1024 / 1024:.2f} MB)")
    return data


def search_for_float(data: bytes, value: float, tolerance: float = 0.1) -> List[int]:
    """Search for a float value in the ROM."""
    matches = []
    target = struct.pack('f', value)
    target_reverse = struct.pack('>f', value)  # Big-endian
    
    pos = 0
    while True:
        pos = data.find(target, pos)
        if pos == -1:
            break
        matches.append(pos)
        pos += 1
    
    # Also search big-endian
    pos = 0
    while True:
        pos = data.find(target_reverse, pos)
        if pos == -1:
            break
        if pos not in matches:
            matches.append(pos)
        pos += 1
    
    return matches


def search_for_int(data: bytes, value: int) -> List[int]:
    """Search for an integer value in the ROM (both endianness)."""
    matches = []
    
    # Little-endian (DS is little-endian)
    target_le = struct.pack('<I', value)
    pos = 0
    while True:
        pos = data.find(target_le, pos)
        if pos == -1:
            break
        matches.append((pos, '<'))
        pos += 1
    
    # Big-endian (just in case)
    target_be = struct.pack('>I', value)
    pos = 0
    while True:
        pos = data.find(target_be, pos)
        if pos == -1:
            break
        if (pos, '>') not in matches:
            matches.append((pos, '>'))
        pos += 1
    
    return matches


def search_for_string(data: bytes, pattern: bytes) -> List[int]:
    """Search for a string pattern in the ROM."""
    matches = []
    pos = 0
    while True:
        pos = data.find(pattern, pos)
        if pos == -1:
            break
        matches.append(pos)
        pos += 1
    return matches


def analyze_file_structure(data: bytes) -> dict:
    """Analyze ROM file structure."""
    print("\n=== File Structure Analysis ===")
    
    # Check for common DS ROM signatures
    signatures = {
        b'NTR': 'Nintendo DS ROM',
        b'BANNER': 'Banner data',
        b'FAT': 'File Allocation Table',
        b'FNT': 'File Name Table',
    }
    
    found = {}
    for sig, name in signatures.items():
        matches = search_for_string(data, sig)
        if matches:
            found[name] = matches
            print(f"Found '{name}' signature at: {[hex(m) for m in matches[:5]]}")
    
    return found


def analyze_timing_constants(data: bytes) -> dict:
    """Search for timing-related constants."""
    print("\n=== Timing Constants Search ===")
    
    results = {}
    
    # Search for BPM values
    print("\nSearching for BPM values...")
    for bpm in KNOWN_BPM_VALUES:
        matches = search_for_float(data, bpm)
        if matches:
            results[f'BPM_{bpm}'] = matches
            print(f"  Found BPM {bpm} at {len(matches)} locations: {[hex(m) for m in matches[:5]]}")
    
    # Search for timing windows
    print("\nSearching for timing window values...")
    for timing in KNOWN_TIMING_VALUES:
        matches = search_for_int(data, timing)
        if matches:
            results[f'TIMING_{timing}'] = matches
            print(f"  Found timing value {timing} at {len(matches)} locations")
            for pos, endian in matches[:3]:
                # Try to read context
                context = data[max(0, pos-16):pos+16]
                print(f"    Offset {hex(pos)} ({endian}): {context.hex()[:32]}...")
    
    # Search for approach times
    print("\nSearching for approach time values...")
    for approach in KNOWN_APPROACH_TIMES:
        matches = search_for_float(data, approach)
        if matches:
            results[f'APPROACH_{approach}'] = matches
            print(f"  Found approach time {approach} at {len(matches)} locations: {[hex(m) for m in matches[:5]]}")
    
    return results


def analyze_audio_files(data: bytes) -> dict:
    """Search for audio file signatures."""
    print("\n=== Audio File Search ===")
    
    # Common DS audio format signatures
    audio_signatures = {
        b'SDAT': 'Nitro Sound Archive',
        b'STRM': 'Streaming audio',
        b'SWAV': 'Wave audio',
        b'SSEQ': 'Sound sequence',
        b'RIFF': 'WAV file (unlikely but possible)',
    }
    
    found = {}
    for sig, name in audio_signatures.items():
        matches = search_for_string(data, sig)
        if matches:
            found[name] = matches
            print(f"Found '{name}' at {len(matches)} locations: {[hex(m) for m in matches[:5]]}")
    
    return found


def analyze_chart_patterns(data: bytes) -> dict:
    """Search for patterns that might indicate chart data."""
    print("\n=== Chart Data Pattern Search ===")
    
    # Look for patterns that might be note data
    # Notes might be stored as: time (uint32), x (uint16), y (uint16), type (uint8)
    
    results = {}
    
    # Search for sequences that might be note arrays
    # Look for repeating patterns of 4-byte values (time) followed by 2-byte values (coordinates)
    
    print("Searching for potential note data patterns...")
    print("(This is speculative - actual format may differ)")
    
    # Look for areas with many small integers (coordinates 0-256, 0-192)
    # This is a heuristic and may produce false positives
    
    return results


def extract_context(data: bytes, offset: int, size: int = 64) -> str:
    """Extract hex context around an offset."""
    start = max(0, offset - size // 2)
    end = min(len(data), offset + size // 2)
    context = data[start:end]
    return context.hex()


def generate_report(rom_path: str, results: dict):
    """Generate a text report of findings."""
    report_path = Path(rom_path).parent / f"{Path(rom_path).stem}_analysis_report.txt"
    
    with open(report_path, 'w') as f:
        f.write(f"EBA ROM Analysis Report\n")
        f.write(f"{'='*60}\n\n")
        f.write(f"ROM: {rom_path}\n")
        f.write(f"Size: {len(results.get('data', b'')):,} bytes\n\n")
        
        if 'structure' in results:
            f.write("File Structure:\n")
            for name, locations in results['structure'].items():
                f.write(f"  {name}: {len(locations)} occurrences\n")
            f.write("\n")
        
        if 'timing' in results:
            f.write("Timing Constants Found:\n")
            for key, locations in results['timing'].items():
                f.write(f"  {key}: {len(locations)} occurrences\n")
            f.write("\n")
        
        if 'audio' in results:
            f.write("Audio Files Found:\n")
            for name, locations in results['audio'].items():
                f.write(f"  {name}: {len(locations)} occurrences\n")
            f.write("\n")
    
    print(f"\nReport saved to: {report_path}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_eba_rom.py <rom_path>")
        print("Example: python analyze_eba_rom.py \"reference/roms/Elite Beat Agents.nds\"")
        sys.exit(1)
    
    rom_path = sys.argv[1]
    
    if not os.path.exists(rom_path):
        print(f"Error: ROM file not found: {rom_path}")
        sys.exit(1)
    
    print("="*60)
    print("EBA ROM Analysis Tool")
    print("="*60)
    
    # Read ROM
    data = read_rom_file(rom_path)
    
    results = {'data': data}
    
    # Analyze file structure
    results['structure'] = analyze_file_structure(data)
    
    # Search for timing constants
    results['timing'] = analyze_timing_constants(data)
    
    # Search for audio files
    results['audio'] = analyze_audio_files(data)
    
    # Search for chart patterns (experimental)
    results['charts'] = analyze_chart_patterns(data)
    
    # Generate report
    generate_report(rom_path, results)
    
    print("\n" + "="*60)
    print("Analysis complete!")
    print("="*60)
    print("\nNext steps:")
    print("1. Review the generated report")
    print("2. Use hex editor to examine interesting offsets")
    print("3. Try extracting ROM file system with dsrom tool")
    print("4. Decompile with dsd to find code references")


if __name__ == '__main__':
    main()

