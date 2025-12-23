#!/usr/bin/env python3
"""
Analyze ARM9 assembly for SEQ file parsing patterns.

Looks for:
- Loops that read bytes sequentially (ldrb/ldrh patterns)
- Validation checks (cmp + branch)
- Opcode dispatch patterns
- File loading functions
"""

import re
from pathlib import Path
from collections import defaultdict

def analyze_asm_file(asm_path: Path):
    """Analyze main_5.s for SEQ-related patterns."""
    print(f"Analyzing {asm_path.name}...")
    print(f"File size: {asm_path.stat().st_size:,} bytes\n")
    
    data = asm_path.read_text(encoding='utf-8', errors='ignore')
    lines = data.split('\n')
    
    # Pattern 1: Sequential byte reading loops
    print("=== Pattern 1: Sequential Byte Reading Loops ===")
    ldrb_pattern = re.compile(r'ldrb\s+r\d+,\s*\[r\d+.*\]')
    ldrh_pattern = re.compile(r'ldrh\s+r\d+,\s*\[r\d+.*\]')
    
    byte_read_loops = []
    for i, line in enumerate(lines):
        if ldrb_pattern.search(line) or ldrh_pattern.search(line):
            # Look for surrounding context (5 lines before/after)
            context_start = max(0, i - 5)
            context_end = min(len(lines), i + 6)
            context = '\n'.join(lines[context_start:context_end])
            byte_read_loops.append((i + 1, context))
    
    print(f"Found {len(byte_read_loops)} byte read operations")
    if byte_read_loops:
        print("\nFirst 5 examples:")
        for line_num, context in byte_read_loops[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context)
    
    # Pattern 2: Validation checks (cmp + conditional branch)
    print("\n=== Pattern 2: Validation Checks (cmp + branch) ===")
    cmp_branch_pattern = re.compile(r'cmp\s+r\d+.*\n.*(?:beq|bne|blt|bgt|ble|bge|bhs|blo)\s+')
    
    validation_checks = []
    for i in range(len(lines) - 1):
        two_lines = lines[i] + '\n' + lines[i + 1]
        if cmp_branch_pattern.search(two_lines):
            context_start = max(0, i - 3)
            context_end = min(len(lines), i + 5)
            context = '\n'.join(lines[context_start:context_end])
            validation_checks.append((i + 1, context))
    
    print(f"Found {len(validation_checks)} validation check patterns")
    if validation_checks:
        print("\nFirst 5 examples:")
        for line_num, context in validation_checks[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context)
    
    # Pattern 3: Opcode dispatch (switch/case patterns)
    print("\n=== Pattern 3: Opcode Dispatch Patterns ===")
    # Look for patterns like: ldrb r0, [r1] followed by cmp r0, #0xXX
    opcode_dispatch = []
    for i in range(len(lines) - 3):
        window = '\n'.join(lines[i:i+4])
        if re.search(r'ldrb\s+r\d+,\s*\[r\d+\]', window) and \
           re.search(r'cmp\s+r\d+,\s*#0x', window):
            context_start = max(0, i - 2)
            context_end = min(len(lines), i + 10)
            context = '\n'.join(lines[context_start:context_end])
            opcode_dispatch.append((i + 1, context))
    
    print(f"Found {len(opcode_dispatch)} potential opcode dispatch patterns")
    if opcode_dispatch:
        print("\nFirst 5 examples:")
        for line_num, context in opcode_dispatch[:5]:
            print(f"\n--- Line {line_num} ---")
            print(context)
    
    # Pattern 4: Function boundaries (thumb_func_start/arm_func_start)
    print("\n=== Pattern 4: Function Count ===")
    func_starts = len(re.findall(r'func_start', data))
    print(f"Found {func_starts} functions")
    
    # Pattern 5: Address references (look for 0x0200XXXX patterns that might be data)
    print("\n=== Pattern 5: Address References ===")
    addr_refs = re.findall(r'0x020[0-9a-fA-F]{5}', data)
    unique_addrs = sorted(set(addr_refs))
    print(f"Found {len(unique_addrs)} unique address references")
    print(f"Sample addresses: {unique_addrs[:10]}")
    
    # Pattern 6: Look for loops with increment/decrement
    print("\n=== Pattern 6: Loop Patterns ===")
    loop_patterns = []
    for i in range(len(lines) - 2):
        window = '\n'.join(lines[i:i+3])
        if re.search(r'(?:add|sub)\s+r\d+,\s*r\d+,\s*#0x[0-9a-fA-F]+', window) and \
           re.search(r'(?:bne|beq|bgt|blt)\s+', window):
            context_start = max(0, i - 2)
            context_end = min(len(lines), i + 5)
            context = '\n'.join(lines[context_start:context_end])
            loop_patterns.append((i + 1, context))
    
    print(f"Found {len(loop_patterns)} loop patterns")
    if loop_patterns:
        print("\nFirst 3 examples:")
        for line_num, context in loop_patterns[:3]:
            print(f"\n--- Line {line_num} ---")
            print(context)
    
    return {
        'byte_reads': len(byte_read_loops),
        'validation_checks': len(validation_checks),
        'opcode_dispatch': len(opcode_dispatch),
        'functions': func_starts,
        'address_refs': len(unique_addrs),
        'loops': len(loop_patterns),
    }

def main():
    asm_path = Path('decompiled/arm9/asm/main_5.s')
    if not asm_path.exists():
        print(f"ERROR: {asm_path} not found")
        return
    
    stats = analyze_asm_file(asm_path)
    
    print("\n=== Summary ===")
    for key, value in stats.items():
        print(f"{key}: {value}")

if __name__ == '__main__':
    main()

