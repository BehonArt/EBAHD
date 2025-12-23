#!/usr/bin/env python3
"""
Aggressive SEQ Format Analysis

Tries multiple approaches to decode SEQ file structure:
- Pattern matching
- Statistical analysis
- Known value correlation
- Entry size detection
"""

import sys
import struct
from pathlib import Path
from typing import List, Tuple, Dict

DS_SCREEN_WIDTH = 256
DS_SCREEN_HEIGHT = 192


def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def analyze_all_entry_sizes(data: bytes, start_offset: int = 128):
    """Try every possible entry size and score them."""
    print("\n" + "="*60)
    print("ENTRY SIZE DETECTION (All Sizes)")
    print("="*60)
    
    remaining = len(data) - start_offset
    candidates = []
    
    for entry_size in range(4, 33):  # Try 4-32 bytes
        if remaining % entry_size == 0:
            count = remaining // entry_size
            if 1 <= count <= 10000:
                # Score this candidate
                score = 0
                issues = []
                
                # Check if times are increasing
                times = []
                valid_coords = 0
                for i in range(min(100, count)):  # Check first 100 entries
                    offset = start_offset + (i * entry_size)
                    if offset + 4 <= len(data):
                        time = struct.unpack('<I', data[offset:offset+4])[0]
                        if 0 <= time <= 300000:
                            times.append(time)
                    
                    # Check for coordinates
                    if entry_size >= 8:
                        if offset + 8 <= len(data):
                            x = struct.unpack('<H', data[offset+4:offset+6])[0]
                            y = struct.unpack('<H', data[offset+6:offset+8])[0]
                            if 0 <= x <= DS_SCREEN_WIDTH and 0 <= y <= DS_SCREEN_HEIGHT:
                                valid_coords += 1
                
                # Score based on increasing times
                if len(times) >= 2:
                    increasing = all(times[j] <= times[j+1] for j in range(len(times)-1))
                    if increasing:
                        score += 100
                    else:
                        issues.append("times not increasing")
                
                # Score based on valid coordinates
                if entry_size >= 8:
                    coord_ratio = valid_coords / min(100, count)
                    score += int(coord_ratio * 50)
                    if coord_ratio < 0.3:
                        issues.append(f"low coord validity ({coord_ratio:.1%})")
                
                candidates.append({
                    'size': entry_size,
                    'count': count,
                    'score': score,
                    'times': len(times),
                    'coords': valid_coords,
                    'issues': issues
                })
    
    # Sort by score
    candidates.sort(key=lambda x: x['score'], reverse=True)
    
    print(f"\nTop 10 candidates:")
    for i, c in enumerate(candidates[:10], 1):
        print(f"\n{i}. Entry size: {c['size']} bytes")
        print(f"   Entries: {c['count']}")
        print(f"   Score: {c['score']}")
        print(f"   Valid times: {c['times']}")
        print(f"   Valid coords: {c['coords']}")
        if c['issues']:
            print(f"   Issues: {', '.join(c['issues'])}")
    
    return candidates[0] if candidates else None


def extract_notes_with_size(data: bytes, entry_size: int, start_offset: int = 128):
    """Extract notes assuming a specific entry size."""
    notes = []
    remaining = len(data) - start_offset
    count = remaining // entry_size
    
    for i in range(count):
        offset = start_offset + (i * entry_size)
        if offset + entry_size > len(data):
            break
        
        entry = data[offset:offset+entry_size]
        note = {'offset': offset, 'raw': entry.hex()}
        
        # Try to extract time
        if entry_size >= 4:
            note['time'] = struct.unpack('<I', entry[:4])[0]
        
        # Try to extract coordinates
        if entry_size >= 8:
            note['x'] = struct.unpack('<H', entry[4:6])[0]
            note['y'] = struct.unpack('<H', entry[6:8])[0]
        
        # Try to extract type/flags
        if entry_size >= 9:
            note['type'] = entry[8]
        if entry_size >= 10:
            note['flags'] = entry[9]
        
        notes.append(note)
    
    return notes


def analyze_note_patterns(notes: List[Dict]):
    """Analyze extracted notes for patterns."""
    print("\n" + "="*60)
    print("NOTE PATTERN ANALYSIS")
    print("="*60)
    
    if not notes:
        print("No notes to analyze")
        return
    
    # Time analysis
    times = [n.get('time', 0) for n in notes if 'time' in n]
    if times:
        print(f"\nTime range: {min(times)} - {max(times)} ms")
        print(f"Time span: {(max(times) - min(times)) / 1000:.2f} seconds")
        print(f"Increasing: {all(times[i] <= times[i+1] for i in range(len(times)-1))}")
        
        # Find gaps
        gaps = [times[i+1] - times[i] for i in range(len(times)-1)]
        if gaps:
            print(f"Average gap: {sum(gaps) / len(gaps):.1f} ms")
            print(f"Min gap: {min(gaps)} ms, Max gap: {max(gaps)} ms")
    
    # Coordinate analysis
    coords = [(n.get('x', 0), n.get('y', 0)) for n in notes if 'x' in n and 'y' in n]
    if coords:
        valid_coords = [(x, y) for x, y in coords if 0 <= x <= DS_SCREEN_WIDTH and 0 <= y <= DS_SCREEN_HEIGHT]
        print(f"\nValid coordinates: {len(valid_coords)} / {len(coords)}")
        if valid_coords:
            x_vals = [x for x, y in valid_coords]
            y_vals = [y for x, y in valid_coords]
            print(f"X range: {min(x_vals)} - {max(x_vals)}")
            print(f"Y range: {min(y_vals)} - {max(y_vals)}")
    
    # Type analysis
    types = [n.get('type', 0) for n in notes if 'type' in n]
    if types:
        type_counts = {}
        for t in types:
            type_counts[t] = type_counts.get(t, 0) + 1
        print(f"\nNote types: {type_counts}")
    
    # Show first 10 notes
    print(f"\nFirst 10 notes:")
    for i, note in enumerate(notes[:10], 1):
        print(f"  {i}. Offset {note['offset']:04x}: ", end="")
        if 'time' in note:
            print(f"Time={note['time']}ms ", end="")
        if 'x' in note and 'y' in note:
            print(f"Pos=({note['x']},{note['y']}) ", end="")
        if 'type' in note:
            print(f"Type={note['type']} ", end="")
        print()


def search_for_bpm_in_file(data: bytes):
    """Search for BPM value (108.0) in various formats."""
    print("\n" + "="*60)
    print("BPM SEARCH")
    print("="*60)
    
    # Search for 108.0 as float
    bpm_float_le = struct.pack('<f', 108.0)  # 42 d8 00 00
    bpm_float_be = struct.pack('>f', 108.0)
    
    # Search for 108 as integer
    bpm_int_le = struct.pack('<I', 108)
    bpm_int_be = struct.pack('>I', 108)
    bpm_short_le = struct.pack('<H', 108)
    bpm_short_be = struct.pack('>H', 108)
    
    searches = [
        ("108.0 float (LE)", bpm_float_le),
        ("108.0 float (BE)", bpm_float_be),
        ("108 int32 (LE)", bpm_int_le),
        ("108 int32 (BE)", bpm_int_be),
        ("108 int16 (LE)", bpm_short_le),
        ("108 int16 (BE)", bpm_short_be),
    ]
    
    found = False
    for name, pattern in searches:
        pos = data.find(pattern)
        if pos != -1:
            print(f"  Found {name} at offset {pos:04x} ({pos})")
            # Show context
            context = data[max(0, pos-8):pos+len(pattern)+8]
            print(f"    Context: {context.hex()}")
            found = True
    
    if not found:
        print("  BPM (108.0) not found in file")
        print("  (BPM might be in separate config or calculated from notes)")


def main():
    if len(sys.argv) < 2:
        print("Usage: python aggressive_seq_analysis.py <seq_file>")
        print("Example: python aggressive_seq_analysis.py rom_extract/eba/files/data/seq/SS01_n.seq_")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    if not Path(file_path).exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    
    print("="*60)
    print("AGGRESSIVE SEQ FORMAT ANALYSIS")
    print("="*60)
    print(f"\nFile: {file_path}")
    
    data = read_file(file_path)
    print(f"Size: {len(data):,} bytes")
    
    # Search for BPM
    search_for_bpm_in_file(data)
    
    # Try all entry sizes
    best_candidate = analyze_all_entry_sizes(data)
    
    if best_candidate:
        print(f"\n" + "="*60)
        print(f"BEST CANDIDATE: {best_candidate['size']} bytes per entry")
        print("="*60)
        
        # Extract notes with best size
        notes = extract_notes_with_size(data, best_candidate['size'])
        analyze_note_patterns(notes)
        
        # Show sample entries
        print(f"\nSample entries (first 5):")
        for i, note in enumerate(notes[:5], 1):
            print(f"\nEntry {i} (offset {note['offset']:04x}):")
            print(f"  Raw: {note['raw']}")
            for key, value in note.items():
                if key not in ('offset', 'raw'):
                    print(f"  {key}: {value}")
    else:
        print("\nNo good entry size candidate found")
        print("Format might be variable-length or more complex")


if __name__ == '__main__':
    main()

