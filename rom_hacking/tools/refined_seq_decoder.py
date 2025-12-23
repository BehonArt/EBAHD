#!/usr/bin/env python3
"""
Refined SEQ Decoder

Understands that opcodes interrupt delta sequences
Tries to decode the full structure properly
"""

import sys
import struct
import json
from pathlib import Path
from typing import List, Dict, Optional

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def decode_with_opcodes(data: bytes, start: int = 128, base_time: int = 5000):
    """Decode considering opcodes interrupt delta sequences."""
    print("="*60)
    print("REFINED DECODER: Opcodes + Delta Times")
    print("="*60)
    
    data_section = data[start:]
    notes = []
    current_time = base_time
    i = 0
    
    # Track opcodes separately
    opcodes = []
    
    while i < len(data_section):
        byte = data_section[i]
        
        # Check if this is an opcode
        is_opcode = False
        if byte in [0x00, 0x01, 0x02, 0x10, 0x17, 0x40]:
            if i + 1 < len(data_section):
                length = data_section[i + 1]
                if 0 < length < 64:
                    if i + 2 + length <= len(data_section):
                        # This is an opcode
                        opcode_data = data_section[i+2:i+2+length]
                        opcodes.append({
                            'offset': start + i,
                            'opcode': byte,
                            'length': length,
                            'data': opcode_data,
                        })
                        i += 2 + length
                        is_opcode = True
        
        if not is_opcode:
            # Try as delta time
            delta = byte
            if 0 < delta < 250:
                current_time += delta
                if current_time <= 300000:
                    note = {
                        'time': current_time,
                        'delta': delta,
                        'offset': start + i,
                    }
                    
                    # Look for coordinates in opcode data that might follow
                    # or in recent opcodes
                    for op in opcodes[-3:]:  # Check last 3 opcodes
                        op_data = op['data']
                        for j in range(0, len(op_data) - 4, 2):
                            x = struct.unpack('<H', op_data[j:j+2])[0]
                            y = struct.unpack('<H', op_data[j+2:j+4])[0]
                            if 0 <= x <= 256 and 0 <= y <= 192:
                                note['x'] = x
                                note['y'] = y
                                note['from_opcode'] = op['opcode']
                                break
                        if 'x' in note:
                            break
                    
                    notes.append(note)
                else:
                    # Time too large, might be wrong
                    break
            
            i += 1
        
        # Limit to prevent infinite loops
        if len(notes) > 1000 or i > len(data_section) - 1:
            break
    
    return notes, opcodes


def analyze_note_distribution(notes: List[Dict]):
    """Analyze note timing distribution."""
    if not notes:
        return
    
    times = [n['time'] for n in notes]
    print(f"\n" + "="*60)
    print("NOTE DISTRIBUTION ANALYSIS")
    print("="*60)
    print(f"\nTotal notes: {len(notes)}")
    print(f"Time range: {min(times)} - {max(times)} ms")
    print(f"Duration: {(max(times) - min(times)) / 1000:.2f} seconds")
    print(f"Notes per second: {len(notes) / ((max(times) - min(times)) / 1000):.2f}")
    
    # Check for gaps
    gaps = [times[i+1] - times[i] for i in range(len(times)-1)]
    if gaps:
        print(f"\nTiming gaps:")
        print(f"  Average: {sum(gaps) / len(gaps):.1f} ms")
        print(f"  Min: {min(gaps)} ms")
        print(f"  Max: {max(gaps)} ms")
    
    # Notes with coordinates
    notes_with_coords = [n for n in notes if 'x' in n and 'y' in n]
    print(f"\nNotes with coordinates: {len(notes_with_coords)} / {len(notes)}")
    
    if notes_with_coords:
        x_vals = [n['x'] for n in notes_with_coords]
        y_vals = [n['y'] for n in notes_with_coords]
        print(f"  X range: {min(x_vals)} - {max(x_vals)}")
        print(f"  Y range: {min(y_vals)} - {max(y_vals)}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python refined_seq_decoder.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    print("="*60)
    print("REFINED SEQ DECODER")
    print("="*60)
    print(f"\nFile: {file_path}")
    print(f"Size: {len(data):,} bytes")
    
    # Get pre-roll
    if len(data) >= 0x54:
        pre_roll = struct.unpack('<I', data[0x50:0x54])[0]
        if pre_roll < 100000:
            base_time = pre_roll
            print(f"Pre-roll: {base_time}ms")
        else:
            base_time = 5000
    else:
        base_time = 5000
    
    # Decode
    notes, opcodes = decode_with_opcodes(data, base_time=base_time)
    
    print(f"\nDecoded: {len(notes)} notes, {len(opcodes)} opcodes")
    
    # Analyze
    analyze_note_distribution(notes)
    
    # Show sample
    print(f"\n" + "="*60)
    print("SAMPLE NOTES")
    print("="*60)
    for i, note in enumerate(notes[:20], 1):
        print(f"\n{i}. Time: {note['time']}ms (delta: {note['delta']})")
        if 'x' in note:
            print(f"   Position: ({note['x']}, {note['y']})")
            if 'from_opcode' in note:
                print(f"   From opcode: 0x{note['from_opcode']:02x}")
        print(f"   Offset: {note['offset']:04x}")


if __name__ == '__main__':
    main()

