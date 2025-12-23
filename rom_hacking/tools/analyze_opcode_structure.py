#!/usr/bin/env python3
"""
Analyze internal structure of opcode payloads

Identifies:
- Length-prefixed sub-blocks
- Repeating patterns/records
- Safe mutation indices (inside record bodies, not headers)
"""

import sys
import struct
from pathlib import Path
from collections import Counter

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def find_length_prefixed_blocks(payload: bytes, min_len: int = 1, max_len: int = 64):
    """Find potential length-prefixed sub-blocks."""
    blocks = []
    i = 0
    
    while i < len(payload) - 1:
        length = payload[i]
        
        if min_len <= length <= max_len and i + 1 + length <= len(payload):
            # Check if next byte after block is also a plausible length
            next_idx = i + 1 + length
            if next_idx < len(payload):
                next_length = payload[next_idx]
                if min_len <= next_length <= max_len:
                    # Likely a length-prefixed block
                    blocks.append({
                        'offset': i,
                        'length': length,
                        'data': payload[i+1:i+1+length],
                        'type': 'length_prefixed'
                    })
                    i += 1 + length
                    continue
        
        i += 1
    
    return blocks


def find_repeating_patterns(payload: bytes, min_record_size: int = 4, max_record_size: int = 16):
    """Find repeating record patterns."""
    patterns = []
    
    for record_size in range(min_record_size, max_record_size + 1):
        if len(payload) < record_size * 2:
            continue
        
        # Try different starting offsets
        for start in range(min(record_size, 8)):  # Check first few offsets
            records = []
            i = start
            
            while i + record_size <= len(payload):
                record = payload[i:i+record_size]
                records.append((i, record))
                i += record_size
            
            if len(records) >= 3:  # At least 3 records
                # Check if records are similar (not all identical, but structured)
                first_bytes = [r[1][0] for r in records]
                if len(set(first_bytes)) <= 3:  # Similar first bytes
                    patterns.append({
                        'start_offset': start,
                        'record_size': record_size,
                        'num_records': len(records),
                        'records': records[:5],  # First 5
                        'type': 'repeating_records'
                    })
    
    return patterns


def find_safe_mutation_indices(payload: bytes, blocks: list, patterns: list):
    """Find byte indices safe to mutate (inside record bodies, not headers)."""
    dangerous = set()
    
    # Mark header bytes (first 8 bytes)
    for i in range(min(8, len(payload))):
        dangerous.add(i)
    
    # Mark length bytes from length-prefixed blocks
    for block in blocks:
        dangerous.add(block['offset'])
    
    # Mark first byte of each repeating record (likely type/opcode)
    for pattern in patterns:
        for i in range(0, len(payload), pattern['record_size']):
            if i < len(payload):
                dangerous.add(i)
    
    # Safe indices are those NOT in dangerous set
    safe = [i for i in range(len(payload)) if i not in dangerous]
    
    return safe, dangerous


def analyze_opcode(data: bytes, op_offset: int):
    """Analyze a single opcode's payload structure."""
    if op_offset + 2 > len(data):
        return None
    
    opcode = data[op_offset]
    length = data[op_offset + 1]
    
    if op_offset + 2 + length > len(data):
        return None
    
    payload = data[op_offset + 2:op_offset + 2 + length]
    
    # Find structure
    length_blocks = find_length_prefixed_blocks(payload)
    repeating = find_repeating_patterns(payload)
    safe_indices, dangerous_indices = find_safe_mutation_indices(payload, length_blocks, repeating)
    
    return {
        'opcode': opcode,
        'offset': op_offset,
        'length': length,
        'payload': payload,
        'length_prefixed_blocks': length_blocks,
        'repeating_patterns': repeating,
        'safe_mutation_indices': safe_indices[:20],  # First 20 safe indices
        'dangerous_indices': sorted(list(dangerous_indices))
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_opcode_structure.py <seq_file> [op_offset_hex]")
        print("Example: python analyze_opcode_structure.py SS01_n.seq_ 0x190")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    if len(sys.argv) >= 3:
        # Analyze specific opcode
        op_offset = int(sys.argv[2], 16)
        result = analyze_opcode(data, op_offset)
        
        if result:
            print(f"\n{'='*60}")
            print(f"Opcode 0x{result['opcode']:02x} @ {hex(result['offset'])} (len {result['length']})")
            print(f"{'='*60}")
            
            print(f"\nPayload (first 64 bytes):")
            print(result['payload'][:64].hex(' '))
            
            if result['length_prefixed_blocks']:
                print(f"\nLength-prefixed blocks found: {len(result['length_prefixed_blocks'])}")
                for i, block in enumerate(result['length_prefixed_blocks'][:5], 1):
                    print(f"  Block {i}: offset {block['offset']}, length {block['length']}, data: {block['data'].hex(' ')[:32]}")
            
            if result['repeating_patterns']:
                print(f"\nRepeating patterns found: {len(result['repeating_patterns'])}")
                for i, pattern in enumerate(result['repeating_patterns'][:3], 1):
                    print(f"  Pattern {i}: record_size={pattern['record_size']}, start={pattern['start_offset']}, records={pattern['num_records']}")
                    print(f"    First 3 records:")
                    for off, rec in pattern['records'][:3]:
                        print(f"      @{off:04x}: {rec.hex(' ')}")
            
            print(f"\nSafe mutation indices (first 20): {result['safe_mutation_indices']}")
            print(f"Dangerous indices (headers/lengths): {result['dangerous_indices']}")
    else:
        # Analyze all 0x02 opcodes
        print(f"Analyzing all 0x02 opcodes in {file_path}...")
        
        opcodes = []
        i = 0x80  # Start of data section
        
        while i < len(data) - 1:
            if data[i] == 0x02:
                length = data[i + 1] if i + 1 < len(data) else 0
                if 0 < length < 128 and i + 2 + length <= len(data):
                    result = analyze_opcode(data, i)
                    if result:
                        opcodes.append(result)
                    i += 2 + length
                    continue
            i += 1
        
        print(f"\nFound {len(opcodes)} opcode 0x02 blocks:")
        for op in opcodes:
            print(f"\n  @{hex(op['offset'])} len={op['length']}")
            if op['repeating_patterns']:
                best = max(op['repeating_patterns'], key=lambda x: x['num_records'])
                print(f"    Best pattern: {best['record_size']}-byte records, {best['num_records']} records")
                print(f"    Safe indices: {op['safe_mutation_indices'][:10]}")


if __name__ == '__main__':
    main()

