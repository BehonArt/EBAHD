#!/usr/bin/env python3
"""
Map opcodes to note types and understand their structure

Analyzes opcode data to determine note types
"""

import sys
import struct
from pathlib import Path
from collections import defaultdict

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def analyze_opcode_data(opcodes: list):
    """Analyze opcode data to find patterns."""
    print("="*60)
    print("OPCODE DATA ANALYSIS")
    print("="*60)
    
    # Group by opcode
    by_opcode = defaultdict(list)
    for op in opcodes:
        by_opcode[op['opcode']].append(op)
    
    for opcode in sorted(by_opcode.keys()):
        entries = by_opcode[opcode]
        print(f"\n{'='*60}")
        print(f"Opcode 0x{opcode:02x}: {len(entries)} entries")
        print(f"{'='*60}")
        
        # Analyze data patterns
        lengths = [len(e['data']) for e in entries]
        print(f"Data lengths: {set(lengths)}")
        print(f"Most common: {max(set(lengths), key=lengths.count)} bytes")
        
        # Look for common patterns in data
        print(f"\nFirst 5 entries analyzed:")
        for i, entry in enumerate(entries[:5], 1):
            data = entry['data']
            print(f"\n  Entry {i} (offset {entry['offset']:04x}, {len(data)} bytes):")
            print(f"    Data: {data.hex()[:64]}{'...' if len(data) > 32 else ''}")
            
            # Try to extract values
            if len(data) >= 2:
                val16 = struct.unpack('<H', data[:2])[0]
                if 0 <= val16 <= 256:
                    print(f"    First uint16: {val16} (possible coord?)")
            
            if len(data) >= 4:
                val32 = struct.unpack('<I', data[:4])[0]
                if 0 <= val32 <= 300000:
                    print(f"    First uint32: {val32} (possible time?)")
            
            # Look for coordinates
            coords_found = []
            for j in range(0, len(data) - 4, 2):
                x = struct.unpack('<H', data[j:j+2])[0]
                y = struct.unpack('<H', data[j+2:j+4])[0]
                if 0 <= x <= 256 and 0 <= y <= 192:
                    coords_found.append((x, y))
            
            if coords_found:
                print(f"    Coordinates found: {coords_found}")
            
            # Look for repeating patterns
            if len(data) >= 4:
                # Check if first 4 bytes repeat
                pattern = data[:4]
                count = data.count(pattern)
                if count > 1:
                    print(f"    Repeating pattern: {pattern.hex()} ({count} times)")


def find_note_type_indicators(opcodes: list, notes: list):
    """Try to find what indicates note types."""
    print("\n" + "="*60)
    print("NOTE TYPE INDICATOR ANALYSIS")
    print("="*60)
    
    # Map notes to nearby opcodes
    note_opcode_map = {}
    
    for note in notes[:50]:  # First 50 notes
        note_offset = note['offset']
        
        # Find closest opcode before this note
        closest_opcode = None
        min_distance = float('inf')
        
        for op in opcodes:
            op_end = op['offset'] + 2 + op['length']
            if op_end <= note_offset:
                distance = note_offset - op_end
                if distance < min_distance:
                    min_distance = distance
                    closest_opcode = op
        
        if closest_opcode and min_distance < 20:  # Within 20 bytes
            note_opcode_map[note['time']] = closest_opcode
    
    print(f"\nMapped {len(note_opcode_map)} notes to opcodes")
    print(f"Average distance: {sum(abs(note['offset'] - (op['offset'] + 2 + op['length'])) for note, op in zip(notes[:len(note_opcode_map)], note_opcode_map.values())) / len(note_opcode_map):.1f} bytes")
    
    # Analyze opcode types for notes
    opcode_counts = defaultdict(int)
    for op in note_opcode_map.values():
        opcode_counts[op['opcode']] += 1
    
    print(f"\nOpcodes associated with notes:")
    for opcode, count in sorted(opcode_counts.items()):
        print(f"  0x{opcode:02x}: {count} notes")


def main():
    if len(sys.argv) < 2:
        print("Usage: python opcode_note_mapper.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    # Decode opcodes
    opcodes = []
    data_section = data[128:]
    i = 0
    
    while i < len(data_section) - 1:
        byte = data_section[i]
        if byte in [0x00, 0x01, 0x02, 0x10, 0x17, 0x40]:
            if i + 1 < len(data_section):
                length = data_section[i + 1]
                if 0 < length < 64:
                    if i + 2 + length <= len(data_section):
                        opcode_data = data_section[i+2:i+2+length]
                        opcodes.append({
                            'offset': 128 + i,
                            'opcode': byte,
                            'length': length,
                            'data': opcode_data,
                        })
                        i += 2 + length
                        continue
        i += 1
        if i > 2000:
            break
    
    # Decode notes (simplified)
    notes = []
    base_time = struct.unpack('<I', data[0x50:0x54])[0] if len(data) >= 0x54 else 5000
    current_time = base_time
    i = 0
    
    while i < len(data_section) and len(notes) < 100:
        # Skip opcodes
        byte = data_section[i]
        if byte in [0x00, 0x01, 0x02, 0x10, 0x17, 0x40]:
            if i + 1 < len(data_section):
                length = data_section[i + 1]
                if 0 < length < 64:
                    i += 2 + length
                    continue
        
        # Try as delta
        delta = byte
        if 0 < delta < 250:
            current_time += delta
            if current_time <= 300000:
                notes.append({
                    'time': current_time,
                    'offset': 128 + i,
                })
        i += 1
    
    print("="*60)
    print("OPCODE-NOTE MAPPER")
    print("="*60)
    print(f"\nFile: {file_path}")
    print(f"Opcodes found: {len(opcodes)}")
    print(f"Notes found: {len(notes)}")
    
    analyze_opcode_data(opcodes)
    find_note_type_indicators(opcodes, notes)


if __name__ == '__main__':
    main()

