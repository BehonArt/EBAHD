#!/usr/bin/env python3
"""
Search assembly code for patterns related to SEQ file loading

Looks for:
- File loading patterns
- Memory operations that might read SEQ data
- Function calls that might parse data
"""

import sys
import re
from pathlib import Path

def read_file(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def find_file_operations(asm_content: str):
    """Find file-related operations."""
    print("="*60)
    print("FILE OPERATION SEARCH")
    print("="*60)
    
    # Look for file-related patterns
    patterns = [
        (r'\.word\s+0x[0-9a-f]+', 'Memory references'),
        (r'ldr\s+r\d+,\s*\[.*\]', 'Load operations'),
        (r'str\s+r\d+,\s*\[.*\]', 'Store operations'),
        (r'bl\s+0x[0-9a-f]+', 'Function calls'),
        (r'\.byte\s+0x[0-9a-f]+', 'Data bytes'),
    ]
    
    for pattern, desc in patterns:
        matches = re.findall(pattern, asm_content, re.IGNORECASE)
        if matches:
            print(f"\n{desc}: {len(matches)} matches")
            # Show first few
            for match in matches[:10]:
                print(f"  {match[:80]}")


def find_data_references(asm_content: str, seq_data: bytes):
    """Find references to SEQ file data in assembly."""
    print("\n" + "="*60)
    print("DATA REFERENCE SEARCH")
    print("="*60)
    
    # Search for first few bytes of SEQ file in assembly
    search_bytes = seq_data[:16]
    search_hex = ' '.join(f'{b:02x}' for b in search_bytes)
    
    # Also try as little-endian words
    if len(seq_data) >= 4:
        first_word = int.from_bytes(seq_data[:4], 'little')
        search_pattern = f'0x{first_word:08x}'
        
        matches = re.findall(f'.*{re.escape(search_pattern)}.*', asm_content, re.IGNORECASE)
        if matches:
            print(f"\nFound reference to first word (0x{first_word:08x}):")
            for match in matches[:5]:
                print(f"  {match[:100]}")


def find_function_patterns(asm_content: str):
    """Find function definitions and calls."""
    print("\n" + "="*60)
    print("FUNCTION PATTERN SEARCH")
    print("="*60)
    
    # Find function definitions
    func_pattern = r'^[a-zA-Z_][a-zA-Z0-9_]*:.*'
    functions = re.findall(func_pattern, asm_content, re.MULTILINE)
    
    print(f"\nFound {len(functions)} function definitions")
    print("First 20:")
    for func in functions[:20]:
        print(f"  {func[:80]}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python search_assembly_for_patterns.py <seq_file>")
        sys.exit(1)
    
    seq_file = sys.argv[1]
    asm_file = "decompiled/arm9/asm/main_5.s"
    
    if not Path(seq_file).exists():
        print(f"Error: SEQ file not found: {seq_file}")
        sys.exit(1)
    
    if not Path(asm_file).exists():
        print(f"Error: Assembly file not found: {asm_file}")
        sys.exit(1)
    
    # Read SEQ file
    with open(seq_file, 'rb') as f:
        seq_data = f.read()
    
    # Read assembly
    asm_content = read_file(asm_file)
    
    print("="*60)
    print("ASSEMBLY PATTERN SEARCH")
    print("="*60)
    print(f"\nSEQ file: {seq_file}")
    print(f"Assembly: {asm_file}")
    
    find_file_operations(asm_content)
    find_data_references(asm_content, seq_data)
    find_function_patterns(asm_content)


if __name__ == '__main__':
    main()

