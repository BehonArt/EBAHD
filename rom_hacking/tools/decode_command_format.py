#!/usr/bin/env python3
"""
Try to decode SEQ as command-based format

Looks for opcodes and tries to interpret commands
"""

import sys
import struct
from pathlib import Path

def read_file(file_path: str) -> bytes:
    with open(file_path, 'rb') as f:
        return f.read()


def decode_commands(data: bytes, start: int = 128):
    """Try to decode as command-based format."""
    print("="*60)
    print("COMMAND-BASED DECODING ATTEMPT")
    print("="*60)
    
    i = start
    commands = []
    
    while i < len(data) - 1:
        cmd_byte = data[i]
        
        # Try different command formats
        # Format 1: [opcode:1][length:1][data:length]
        if i + 1 < len(data):
            length = data[i + 1]
            if 0 < length < 64:  # Reasonable length
                if i + 2 + length <= len(data):
                    cmd_data = data[i+2:i+2+length]
                    commands.append({
                        'offset': i,
                        'opcode': cmd_byte,
                        'length': length,
                        'data': cmd_data,
                        'format': 'opcode+len8+data'
                    })
                    i += 2 + length
                    continue
        
        # Format 2: [opcode:1][length:2][data:length]
        if i + 3 < len(data):
            length = struct.unpack('<H', data[i+1:i+3])[0]
            if 0 < length < 256:  # Reasonable length
                if i + 3 + length <= len(data):
                    cmd_data = data[i+3:i+3+length]
                    commands.append({
                        'offset': i,
                        'opcode': cmd_byte,
                        'length': length,
                        'data': cmd_data,
                        'format': 'opcode+len16+data'
                    })
                    i += 3 + length
                    continue
        
        # Format 3: [opcode:1][data:fixed] (try common sizes)
        for fixed_size in [4, 6, 8, 12]:
            if i + 1 + fixed_size <= len(data):
                cmd_data = data[i+1:i+1+fixed_size]
                # Check if next byte could be new opcode
                if i + 1 + fixed_size < len(data):
                    next_byte = data[i + 1 + fixed_size]
                    # If next byte looks like opcode (common values)
                    if next_byte in [0x00, 0x01, 0x02, 0x10, 0x17]:
                        commands.append({
                            'offset': i,
                            'opcode': cmd_byte,
                            'length': fixed_size,
                            'data': cmd_data,
                            'format': f'opcode+fixed{fixed_size}'
                        })
                        i += 1 + fixed_size
                        break
            else:
                break
        else:
            # No match, advance by 1
            i += 1
            if len(commands) > 0 and i - commands[-1]['offset'] > 100:
                break  # Too far, stop
    
    return commands


def analyze_commands(commands: list):
    """Analyze decoded commands for patterns."""
    print(f"\nDecoded {len(commands)} commands")
    
    if not commands:
        print("No commands decoded")
        return
    
    # Group by opcode
    opcode_counts = {}
    for cmd in commands:
        opcode = cmd['opcode']
        opcode_counts[opcode] = opcode_counts.get(opcode, 0) + 1
    
    print(f"\nOpcode frequency (top 20):")
    sorted_opcodes = sorted(opcode_counts.items(), key=lambda x: x[1], reverse=True)
    for opcode, count in sorted_opcodes[:20]:
        print(f"  0x{opcode:02x}: {count} times")
    
    # Show first 20 commands
    print(f"\nFirst 20 commands:")
    for i, cmd in enumerate(commands[:20], 1):
        print(f"\n  {i}. Offset {cmd['offset']:04x}: Opcode 0x{cmd['opcode']:02x}")
        print(f"     Format: {cmd['format']}")
        print(f"     Length: {cmd['length']}")
        print(f"     Data: {cmd['data'].hex()[:32]}{'...' if len(cmd['data']) > 16 else ''}")
        
        # Try to interpret data
        if cmd['length'] >= 4:
            time = struct.unpack('<I', cmd['data'][:4])[0]
            if 0 <= time <= 300000:
                print(f"     Possible time: {time} ms")
        
        if cmd['length'] >= 8:
            x = struct.unpack('<H', cmd['data'][4:6])[0]
            y = struct.unpack('<H', cmd['data'][6:8])[0]
            if 0 <= x <= 256 and 0 <= y <= 192:
                print(f"     Possible coords: ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        print("Usage: python decode_command_format.py <seq_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    data = read_file(file_path)
    
    commands = decode_commands(data)
    analyze_commands(commands)


if __name__ == '__main__':
    main()

