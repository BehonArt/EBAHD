#!/usr/bin/env python3
"""
Decode delta-encoded times systematically

Tries to extract all note times from SEQ file
"""

import sys
import struct
from pathlib import Path
from typing import List, Tuple

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def decode_times_delta(data: bytes, start: int = 128, base_time: int = 5000):
    """Decode delta-encoded times starting from base_time."""
    print("="*60)
    print("DELTA-ENCODED TIME DECODING")
    print("="*60)
    
    data_section = data[start:]
    times = []
    current_time = base_time  # Start from pre-roll
    
    # Try different interpretations
    interpretations = []
    
    # Method 1: uint16 deltas, every 2 bytes
    times_16 = []
    time_16 = base_time
    for i in range(0, len(data_section) - 2, 2):
        delta = struct.unpack('<H', data_section[i:i+2])[0]
        if 0 < delta < 20000:  # Reasonable delta (0-20 seconds)
            time_16 += delta
            if time_16 <= 300000:  # Total time reasonable
                times_16.append((start + i, time_16, delta))
            else:
                break
    
    if len(times_16) > 10:
        interpretations.append(('uint16_delta_2byte', times_16))
        print(f"\n[OK] Method 1 (uint16, 2-byte aligned): {len(times_16)} times")
        print(f"     First 10: {[(t, d) for _, t, d in times_16[:10]]}")
    
    # Method 2: uint16 deltas, byte-aligned
    times_16_any = []
    for offset in range(start, len(data) - 2):
        delta = struct.unpack('<H', data[offset:offset+2])[0]
        if 0 < delta < 20000:
            # Check if this creates a valid sequence
            test_times = []
            test_time = base_time
            test_offset = offset
            while test_offset < len(data) - 2 and len(test_times) < 50:
                test_delta = struct.unpack('<H', data[test_offset:test_offset+2])[0]
                if 0 < test_delta < 20000:
                    test_time += test_delta
                    if test_time <= 300000:
                        test_times.append((test_offset, test_time, test_delta))
                        test_offset += 2
                    else:
                        break
                else:
                    break
            
            if len(test_times) >= 20:  # Good sequence
                times_16_any = test_times
                break
    
    if len(times_16_any) > 10:
        interpretations.append(('uint16_delta_any', times_16_any))
        print(f"\n[OK] Method 2 (uint16, any alignment): {len(times_16_any)} times")
        print(f"     Starting at offset {times_16_any[0][0]:04x}")
        print(f"     First 10: {[(t, d) for _, t, d in times_16_any[:10]]}")
    
    # Method 3: uint8 deltas (smaller increments)
    times_8 = []
    time_8 = base_time
    for i in range(len(data_section)):
        delta = data_section[i]
        if 0 < delta < 250:  # Reasonable uint8 delta
            time_8 += delta
            if time_8 <= 300000:
                times_8.append((start + i, time_8, delta))
            else:
                break
    
    if len(times_8) > 50:
        interpretations.append(('uint8_delta', times_8))
        print(f"\n[OK] Method 3 (uint8 delta): {len(times_8)} times")
        print(f"     First 10: {[(t, d) for _, t, d in times_8[:10]]}")
    
    # Find best interpretation
    if interpretations:
        best = max(interpretations, key=lambda x: len(x[1]))
        print(f"\n[OK] Best interpretation: {best[0]} with {len(best[1])} times")
        return best[1]
    
    return []


def extract_note_data_around_times(data: bytes, times: List[Tuple]):
    """Extract data around each time value to find note structure."""
    print("\n" + "="*60)
    print("NOTE DATA EXTRACTION")
    print("="*60)
    
    if not times:
        print("No times to analyze")
        return
    
    print(f"\nAnalyzing data around {len(times)} time values...")
    
    # For each time, look at surrounding bytes
    note_structures = []
    
    for i, (offset, time, delta) in enumerate(times[:20]):  # First 20
        # Look at 16 bytes around the time
        context_start = max(0, offset - 8)
        context_end = min(len(data), offset + 16)
        context = data[context_start:context_end]
        
        # Try to extract note info
        note = {
            'index': i,
            'time': time,
            'offset': offset,
            'context': context.hex(),
            'before': data[max(0, offset-8):offset].hex(),
            'after': data[offset:min(len(data), offset+16)].hex(),
        }
        
        # Try to find coordinates in context
        for j in range(len(context) - 4):
            x = struct.unpack('<H', context[j:j+2])[0]
            y = struct.unpack('<H', context[j+2:j+4])[0]
            if 0 <= x <= 256 and 0 <= y <= 192:
                note['coords'] = (x, y)
                note['coord_offset'] = context_start + j
                break
        
        note_structures.append(note)
    
    # Print analysis
    print(f"\nFirst 10 note structures:")
    for note in note_structures[:10]:
        print(f"\n  Note {note['index']}: Time={note['time']}ms at offset {note['offset']:04x}")
        if 'coords' in note:
            print(f"    Coords: {note['coords']} at offset {note['coord_offset']:04x}")
        print(f"    Context: {note['context']}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python decode_delta_times.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    print("="*60)
    print("DELTA TIME DECODER")
    print("="*60)
    print(f"\nFile: {file_path}")
    print(f"Size: {len(data)} bytes")
    
    # Get pre-roll from header
    if len(data) >= 0x54:
        pre_roll = struct.unpack('<I', data[0x50:0x54])[0]
        if pre_roll < 100000:  # Reasonable
            print(f"Pre-roll from header: {pre_roll}ms")
            base_time = pre_roll
        else:
            base_time = 5000  # Default
            print(f"Using default base time: {base_time}ms")
    else:
        base_time = 5000
    
    # Decode times
    times = decode_times_delta(data, base_time=base_time)
    
    # Extract note data
    if times:
        extract_note_data_around_times(data, times)


if __name__ == '__main__':
    main()

