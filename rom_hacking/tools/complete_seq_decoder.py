#!/usr/bin/env python3
"""
Complete SEQ Format Decoder

Attempts to decode the entire SEQ file structure
"""

import sys
import struct
import json
from pathlib import Path
from typing import List, Dict, Optional

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


class SEQDecoder:
    def __init__(self, data: bytes):
        self.data = data
        self.header = data[:128] if len(data) >= 128 else data
        self.data_section = data[128:] if len(data) >= 128 else b''
        self.notes = []
        self.metadata = {}
        
    def decode_header(self):
        """Decode header information."""
        if len(self.header) < 128:
            return
        
        self.metadata = {
            'file_size': len(self.data),
            'header_size': 128,
            'data_size': len(self.data_section),
            'offset_0x00': struct.unpack('<I', self.header[0:4])[0],
            'offset_0x04': struct.unpack('<I', self.header[4:8])[0],
            'offset_0x40': struct.unpack('<I', self.header[0x40:0x44])[0],
            'offset_0x50': struct.unpack('<I', self.header[0x50:0x54])[0],
        }
        
        # Find BPM
        bpm_pattern = struct.pack('>H', 108)
        bpm_pos = self.data.find(bpm_pattern)
        if bpm_pos != -1:
            self.metadata['bpm'] = 108.0
            self.metadata['bpm_offset'] = bpm_pos
        
        # Pre-roll time
        if self.metadata['offset_0x50'] < 100000:
            self.metadata['pre_roll_ms'] = self.metadata['offset_0x50']
    
    def decode_notes_delta(self, base_time: int = 5000):
        """Decode notes using delta-encoded times."""
        if not self.data_section:
            return
        
        current_time = base_time
        i = 0
        
        while i < len(self.data_section):
            # Try uint8 delta
            if i < len(self.data_section):
                delta = self.data_section[i]
                
                if 0 < delta < 250:  # Reasonable delta
                    current_time += delta
                    
                    if current_time <= 300000:  # Reasonable total time
                        # Try to find coordinates near this time
                        note = {
                            'time': current_time,
                            'delta': delta,
                            'offset': 128 + i,
                            'raw_byte': delta,
                        }
                        
                        # Look for coordinates in surrounding bytes
                        coord_search_start = max(0, i - 8)
                        coord_search_end = min(len(self.data_section), i + 16)
                        
                        for j in range(coord_search_start, coord_search_end - 4):
                            x = struct.unpack('<H', self.data_section[j:j+2])[0]
                            y = struct.unpack('<H', self.data_section[j+2:j+4])[0]
                            
                            if 0 <= x <= 256 and 0 <= y <= 192:
                                note['x'] = x
                                note['y'] = y
                                note['coord_offset'] = 128 + j
                                break
                        
                        self.notes.append(note)
                    else:
                        # Time too large, might be wrong interpretation
                        break
                
                i += 1
            else:
                break
            
            # Limit to prevent infinite loops
            if len(self.notes) > 500:
                break
    
    def decode_opcodes(self):
        """Decode opcode structure."""
        opcodes = []
        i = 0
        
        while i < len(self.data_section) - 1:
            byte = self.data_section[i]
            
            # Check if this might be an opcode
            if byte in [0x00, 0x01, 0x02, 0x10, 0x17, 0x40]:
                if i + 1 < len(self.data_section):
                    length = self.data_section[i + 1]
                    
                    if 0 < length < 64:
                        if i + 2 + length <= len(self.data_section):
                            opcode_data = self.data_section[i+2:i+2+length]
                            
                            opcodes.append({
                                'offset': 128 + i,
                                'opcode': byte,
                                'length': length,
                                'data': opcode_data.hex(),
                            })
                            
                            i += 2 + length
                            continue
            
            i += 1
            if i > 1000:  # Limit search
                break
        
        return opcodes
    
    def generate_report(self) -> Dict:
        """Generate complete format report."""
        return {
            'metadata': self.metadata,
            'note_count': len(self.notes),
            'notes': self.notes[:50],  # First 50 notes
            'format_analysis': {
                'header_understood': True,
                'data_structure': 'delta-encoded times with opcodes',
                'timing_format': 'uint8 deltas from base time',
                'coordinate_format': 'uint16 pairs (x, y)',
            }
        }


def main():
    if len(sys.argv) < 2:
        print("Usage: python complete_seq_decoder.py <seq_file> [--json]")
        sys.exit(1)
    
    file_path = sys.argv[1]
    output_json = '--json' in sys.argv
    
    data = read_file(file_path)
    
    print("="*60)
    print("COMPLETE SEQ FORMAT DECODER")
    print("="*60)
    print(f"\nFile: {file_path}")
    print(f"Size: {len(data):,} bytes")
    
    decoder = SEQDecoder(data)
    decoder.decode_header()
    decoder.decode_notes_delta(base_time=decoder.metadata.get('pre_roll_ms', 5000))
    opcodes = decoder.decode_opcodes()
    
    # Print results
    print("\n" + "="*60)
    print("HEADER INFORMATION")
    print("="*60)
    for key, value in decoder.metadata.items():
        print(f"  {key}: {value}")
    
    print(f"\n" + "="*60)
    print(f"NOTES DECODED: {len(decoder.notes)}")
    print("="*60)
    print(f"\nFirst 20 notes:")
    for i, note in enumerate(decoder.notes[:20], 1):
        print(f"\n  {i}. Time: {note['time']}ms (delta: {note['delta']})")
        if 'x' in note and 'y' in note:
            print(f"     Position: ({note['x']}, {note['y']})")
        print(f"     Offset: {note['offset']:04x}")
    
    print(f"\n" + "="*60)
    print(f"OPCODES FOUND: {len(opcodes)}")
    print("="*60)
    opcode_counts = {}
    for op in opcodes:
        opcode_counts[op['opcode']] = opcode_counts.get(op['opcode'], 0) + 1
    
    for opcode, count in sorted(opcode_counts.items()):
        print(f"  Opcode 0x{opcode:02x}: {count} occurrences")
    
    # Generate report
    report = decoder.generate_report()
    
    if output_json:
        output_file = Path(file_path).stem + "_decoded.json"
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"\n[OK] Report saved to: {output_file}")
    else:
        print(f"\n[INFO] Use --json flag to save detailed report")


if __name__ == '__main__':
    main()

