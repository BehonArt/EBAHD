#!/usr/bin/env python3
"""
Search ARM9 assembly for SEQ file parsing code.

Looks for:
- File loading patterns (NitroFS access)
- Opcode parsing loops
- Validation checks
- Data structure initialization
"""

import re
from pathlib import Path
from collections import defaultdict

def search_file_loading_patterns(asm_path: Path):
    """Search for file loading patterns."""
    print("=== Searching for File Loading Patterns ===")
    
    data = asm_path.read_text(encoding='utf-8', errors='ignore')
    lines = data.split('\n')
    
    # Pattern: Function calls that might load files
    # Look for bl (branch with link) instructions
    bl_pattern = re.compile(r'\s+bl\s+0x[0-9a-fA-F]+')
    
    # Pattern: Memory operations that might access file data
    # Look for ldr/str with large offsets (data structures)
    ldr_large_offset = re.compile(r'ldr\s+r\d+,\s*\[r\d+,\s*#0x[2-9a-fA-F][0-9a-fA-F]{2,3}\]')
    
    file_loading_candidates = []
    for i, line in enumerate(lines):
        if bl_pattern.search(line):
            # Get context
            context_start = max(0, i - 5)
            context_end = min(len(lines), i + 10)
            context = '\n'.join(lines[context_start:context_end])
            
            # Check if context suggests file operations
            if any(keyword in context.lower() for keyword in ['load', 'read', 'file', 'data', 'offset']):
                file_loading_candidates.append((i + 1, context))
    
    print(f"Found {len(file_loading_candidates)} potential file loading patterns")
    if file_loading_candidates:
        print("\nFirst 5 examples:")
        for line_num, context in file_loading_candidates[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context[:500])  # Limit output
    
    return file_loading_candidates

def search_opcode_parsing_patterns(asm_path: Path):
    """Search for opcode parsing patterns."""
    print("\n=== Searching for Opcode Parsing Patterns ===")
    
    data = asm_path.read_text(encoding='utf-8', errors='ignore')
    lines = data.split('\n')
    
    # Pattern: Read byte, compare to constant, branch (opcode dispatch)
    opcode_patterns = []
    for i in range(len(lines) - 5):
        window = '\n'.join(lines[i:i+6])
        
        # Look for: ldrb → cmp → branch (switch/case pattern)
        if re.search(r'ldrb\s+r\d+', window) and \
           re.search(r'cmp\s+r\d+,\s*#0x[0-9a-fA-F]+', window) and \
           (re.search(r'beq|bne|blt|bgt|ble|bge', window) or \
            re.search(r'addls\s+pc', window) or \
            re.search(r'ldr\s+pc', window)):
            
            context_start = max(0, i - 3)
            context_end = min(len(lines), i + 15)
            context = '\n'.join(lines[context_start:context_end])
            opcode_patterns.append((i + 1, context))
    
    print(f"Found {len(opcode_patterns)} potential opcode parsing patterns")
    if opcode_patterns:
        print("\nFirst 5 examples:")
        for line_num, context in opcode_patterns[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context[:500])
    
    return opcode_patterns

def search_validation_patterns(asm_path: Path):
    """Search for validation patterns that might cause hangs."""
    print("\n=== Searching for Validation Patterns ===")
    
    data = asm_path.read_text(encoding='utf-8', error='ignore')
    lines = data.split('\n')
    
    # Pattern: Compare + branch that might be validation
    validation_patterns = []
    for i in range(len(lines) - 2):
        two_lines = lines[i] + '\n' + lines[i + 1]
        
        # Look for: cmp → beq/bne (null check or range check)
        if re.search(r'cmp\s+r\d+,\s*#0x[0-9a-fA-F]+', two_lines) and \
           re.search(r'beq|bne', two_lines):
            
            # Get more context
            context_start = max(0, i - 5)
            context_end = min(len(lines), i + 8)
            context = '\n'.join(lines[context_start:context_end])
            
            # Check if it looks like validation (null check, range check, etc.)
            if any(keyword in context.lower() for keyword in ['cmp', 'beq', 'bne', 'blt', 'bgt']):
                validation_patterns.append((i + 1, context))
    
    print(f"Found {len(validation_patterns)} potential validation patterns")
    if validation_patterns:
        print("\nFirst 5 examples:")
        for line_num, context in validation_patterns[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context[:500])
    
    return validation_patterns

def search_loop_patterns(asm_path: Path):
    """Search for loops that might parse data structures."""
    print("\n=== Searching for Loop Patterns ===")
    
    data = asm_path.read_text(encoding='utf-8', errors='ignore')
    lines = data.split('\n')
    
    # Pattern: Loop with increment and conditional branch
    loop_patterns = []
    for i in range(len(lines) - 4):
        window = '\n'.join(lines[i:i+5])
        
        # Look for: add/sub → cmp → branch (loop pattern)
        if (re.search(r'(?:add|sub)\s+r\d+', window) or \
            re.search(r'ldr.*,\s*\[.*\]!', window)) and \
           re.search(r'cmp\s+r\d+', window) and \
           re.search(r'(?:bne|beq|blt|bgt|ble|bge)\s+', window):
            
            context_start = max(0, i - 3)
            context_end = min(len(lines), i + 10)
            context = '\n'.join(lines[context_start:context_end])
            loop_patterns.append((i + 1, context))
    
    print(f"Found {len(loop_patterns)} potential loop patterns")
    if loop_patterns:
        print("\nFirst 5 examples:")
        for line_num, context in loop_patterns[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context[:500])
    
    return loop_patterns

def search_specific_opcode_handler(asm_path: Path, opcode: int = 0x02):
    """Search for code that might handle a specific opcode."""
    print(f"\n=== Searching for Opcode 0x{opcode:02X} Handler ===")
    
    data = asm_path.read_text(encoding='utf-8', errors='ignore')
    lines = data.split('\n')
    
    # Look for comparisons to the specific opcode value
    opcode_str = f'#0x{opcode:02x}' if opcode < 0x10 else f'#0x{opcode:x}'
    handler_patterns = []
    
    for i, line in enumerate(lines):
        if opcode_str in line.lower() and 'cmp' in line.lower():
            context_start = max(0, i - 10)
            context_end = min(len(lines), i + 20)
            context = '\n'.join(lines[context_start:context_end])
            handler_patterns.append((i + 1, context))
    
    print(f"Found {len(handler_patterns)} potential opcode 0x{opcode:02X} handlers")
    if handler_patterns:
        print("\nFirst 5 examples:")
        for line_num, context in handler_patterns[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context[:800])
    
    return handler_patterns

def main():
    asm_path = Path('decompiled/arm9/asm/main_5.s')
    if not asm_path.exists():
        print(f"ERROR: {asm_path} not found")
        return
    
    print(f"Analyzing {asm_path.name} for SEQ parsing code...\n")
    
    # Run all searches
    file_loading = search_file_loading_patterns(asm_path)
    opcode_parsing = search_opcode_parsing_patterns(asm_path)
    validation = search_validation_patterns(asm_path)
    loops = search_loop_patterns(asm_path)
    opcode_02_handler = search_specific_opcode_handler(asm_path, 0x02)
    
    print("\n=== Summary ===")
    print(f"File loading patterns: {len(file_loading)}")
    print(f"Opcode parsing patterns: {len(opcode_parsing)}")
    print(f"Validation patterns: {len(validation)}")
    print(f"Loop patterns: {len(loops)}")
    print(f"Opcode 0x02 handlers: {len(opcode_02_handler)}")
    
    # Save interesting patterns to file
    output_path = Path('rom_hacking/docs/asm_seq_patterns.txt')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with output_path.open('w', encoding='utf-8') as f:
        f.write("=== File Loading Patterns ===\n\n")
        for line_num, context in file_loading[:10]:
            f.write(f"--- Line {line_num} ---\n{context}\n\n")
        
        f.write("\n=== Opcode Parsing Patterns ===\n\n")
        for line_num, context in opcode_parsing[:10]:
            f.write(f"--- Line {line_num} ---\n{context}\n\n")
        
        f.write("\n=== Opcode 0x02 Handler Candidates ===\n\n")
        for line_num, context in opcode_02_handler[:10]:
            f.write(f"--- Line {line_num} ---\n{context}\n\n")
    
    print(f"\nSaved detailed patterns to: {output_path}")

if __name__ == '__main__':
    main()

