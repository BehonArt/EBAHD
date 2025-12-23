#!/usr/bin/env python3
"""
Basic SEQ Repacker - Iterative Approach

This is a WORK IN PROGRESS repacker that we'll refine as we understand the format.
For now, it can:
- Read SEQ file
- Extract what we can identify
- Write back (preserving structure we don't understand)
"""

import sys
import struct
from pathlib import Path
from typing import List, Dict, Optional

class SEQFile:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data = None
        self.header = None
        self.data_section = None
        self.notes = []
        
    def load(self):
        """Load SEQ file."""
        with open(self.file_path, 'rb') as f:
            self.data = f.read()
        
        # Assume 128-byte header
        if len(self.data) >= 128:
            self.header = self.data[:128]
            self.data_section = self.data[128:]
        else:
            self.header = self.data
            self.data_section = b''
    
    def get_header_value(self, offset: int, size: int = 4) -> int:
        """Get value from header at offset."""
        if offset + size > len(self.header):
            return 0
        if size == 4:
            return struct.unpack('<I', self.header[offset:offset+4])[0]
        elif size == 2:
            return struct.unpack('<H', self.header[offset:offset+2])[0]
        elif size == 1:
            return self.header[offset]
        return 0
    
    def find_bpm(self) -> Optional[float]:
        """Try to find BPM in file."""
        # Search for 108.0 as float
        bpm_pattern = struct.pack('<f', 108.0)
        pos = self.data.find(bpm_pattern)
        if pos != -1:
            return 108.0
        
        # Search for 108 as int16
        bpm_int = struct.pack('>H', 108)
        pos = self.data.find(bpm_int)
        if pos != -1:
            return 108.0
        
        return None
    
    def extract_notes_basic(self):
        """Basic note extraction - will improve as we understand format."""
        # For now, just store the data section
        # We'll decode it properly once we understand the format
        self.notes = [{'raw': self.data_section.hex()}]
    
    def save(self, output_path: str):
        """Save SEQ file (preserving structure)."""
        # Reconstruct file
        output_data = self.header + self.data_section
        
        with open(output_path, 'wb') as f:
            f.write(output_data)
        
        print(f"Saved to: {output_path}")
        print(f"Size: {len(output_data)} bytes")
    
    def modify_note(self, note_index: int, new_x: int = None, new_y: int = None):
        """Modify a note - placeholder for now."""
        # TODO: Implement once we understand format
        print(f"Note modification not yet implemented (format unknown)")
        pass
    
    def info(self):
        """Print file information."""
        print("="*60)
        print("SEQ FILE INFO")
        print("="*60)
        print(f"File: {self.file_path}")
        print(f"Size: {len(self.data)} bytes")
        print(f"Header: {len(self.header)} bytes")
        print(f"Data section: {len(self.data_section)} bytes")
        
        # Header values
        print(f"\nHeader values:")
        print(f"  Offset 0x00: 0x{self.get_header_value(0):08x} ({self.get_header_value(0)})")
        print(f"  Offset 0x04: 0x{self.get_header_value(4):08x} ({self.get_header_value(4)})")
        print(f"  Offset 0x40: 0x{self.get_header_value(0x40):08x} ({self.get_header_value(0x40)} ms)")
        print(f"  Offset 0x50: 0x{self.get_header_value(0x50):08x} ({self.get_header_value(0x50)} ms)")
        
        # BPM
        bpm = self.find_bpm()
        if bpm:
            print(f"\nBPM: {bpm}")
        else:
            print(f"\nBPM: Not found in file")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python basic_seq_repacker.py info <seq_file>")
        print("  python basic_seq_repacker.py copy <input> <output>")
        print("  python basic_seq_repacker.py modify <input> <output>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "info":
        if len(sys.argv) < 3:
            print("Error: Need file path")
            sys.exit(1)
        
        seq = SEQFile(sys.argv[2])
        seq.load()
        seq.info()
    
    elif command == "copy":
        if len(sys.argv) < 4:
            print("Error: Need input and output paths")
            sys.exit(1)
        
        seq = SEQFile(sys.argv[2])
        seq.load()
        seq.save(sys.argv[3])
        print("\n[OK] File copied (structure preserved)")
    
    elif command == "modify":
        if len(sys.argv) < 4:
            print("Error: Need input and output paths")
            sys.exit(1)
        
        seq = SEQFile(sys.argv[2])
        seq.load()
        # TODO: Add modification logic
        seq.save(sys.argv[3])
        print("\n[!] Modification not yet implemented")
    
    else:
        print(f"Unknown command: {command}")


if __name__ == '__main__':
    main()

