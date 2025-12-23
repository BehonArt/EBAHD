#!/usr/bin/env python3
"""
Scan all SEQ files for opcode 0x02 blocks and extract record0[2] values.
Build histogram and per-type analysis to infer valid enum range.
"""

import sys
from pathlib import Path
from collections import defaultdict, Counter

def scan_seq_file(seq_path: Path):
    """Scan a single SEQ file for opcode 0x02 blocks and extract record0[2]."""
    try:
        data = seq_path.read_bytes()
    except Exception as e:
        print(f"Error reading {seq_path}: {e}", file=sys.stderr)
        return []
    
    if len(data) < 128:
        return []
    
    data_section = data[128:]
    results = []
    i = 0
    
    while i < len(data_section) - 1:
        # Look for opcode 0x02
        if data_section[i] == 0x02:
            length = data_section[i + 1] if i + 1 < len(data_section) else 0
            
            # Opcode 0x02 blocks are typically 77-99 bytes
            if 14 <= length < 100 and i + 2 + length <= len(data_section):
                payload = data_section[i + 2:i + 2 + length]
                
                # Look for 14-byte record pattern starting at offset 6
                if len(payload) >= 20:  # At least 6 bytes + 14 bytes for first record
                    # Check if there's a pattern of 14-byte records
                    # Record0 starts at payload offset 6
                    record0_start = 6
                    if record0_start + 14 <= len(payload):
                        record0 = payload[record0_start:record0_start + 14]
                        record0_type = record0[0]  # First byte is type
                        record0_index8 = record0[2]  # Third byte (index 2 in record)
                        
                        results.append({
                            'file': seq_path.name,
                            'op_offset': 128 + i,
                            'length': length,
                            'record0_type': record0_type,
                            'record0_index8': record0_index8,
                        })
        
        i += 1
        if i > len(data_section) - 10:
            break
    
    return results

def main():
    # Try multiple possible paths
    possible_paths = [
        Path("rom_extract/eba/data/seq"),
        Path("rom_hacking/tmp_extract/v13a/files/data/seq"),
        Path("rom_hacking/tmp_extract") / "v13a" / "files" / "data" / "seq",
    ]
    
    seq_dir = None
    for path in possible_paths:
        if path.exists():
            seq_dir = path
            break
    
    if seq_dir is None:
        # Try to find any .seq_ files
        import glob
        seq_files = list(Path(".").rglob("*.seq_"))
        if seq_files:
            seq_dir = seq_files[0].parent
            print(f"Using found directory: {seq_dir}")
        else:
            print(f"Error: Could not find SEQ directory. Tried: {possible_paths}", file=sys.stderr)
            sys.exit(1)
    if not seq_dir.exists():
        print(f"Error: {seq_dir} does not exist", file=sys.stderr)
        sys.exit(1)
    
    all_results = []
    for seq_file in sorted(seq_dir.glob("*.seq_")):
        results = scan_seq_file(seq_file)
        all_results.extend(results)
    
    print(f"Scanned {len(sorted(seq_dir.glob('*.seq_')))} files")
    print(f"Found {len(all_results)} opcode 0x02 blocks with record0 data")
    print()
    
    # Build histogram
    index8_values = [r['record0_index8'] for r in all_results]
    histogram = Counter(index8_values)
    
    print("=" * 60)
    print("HISTOGRAM: record0[2] (payload index 8) values")
    print("=" * 60)
    for value in sorted(histogram.keys()):
        count = histogram[value]
        pct = (count / len(all_results)) * 100
        bar = "█" * (count // max(1, len(all_results) // 50))
        print(f"  0x{value:02x} ({value:3d}): {count:4d} ({pct:5.1f}%) {bar}")
    
    print()
    
    # Per-type analysis
    print("=" * 60)
    print("PER-TYPE ANALYSIS: record0[2] by record0[0] (type)")
    print("=" * 60)
    by_type = defaultdict(list)
    for r in all_results:
        by_type[r['record0_type']].append(r['record0_index8'])
    
    for type_val in sorted(by_type.keys()):
        values = by_type[type_val]
        if values:
            min_val = min(values)
            max_val = max(values)
            unique = sorted(set(values))
            print(f"  Type 0x{type_val:02x}: min={min_val}, max={max_val}, unique={unique}")
            print(f"    Count: {len(values)}, Values: {Counter(values)}")
    
    print()
    
    # Value 0 analysis
    print("=" * 60)
    print("VALUE 0 ANALYSIS: Files where record0[2] == 0")
    print("=" * 60)
    zero_results = [r for r in all_results if r['record0_index8'] == 0]
    print(f"Found {len(zero_results)} instances of value 0")
    
    if zero_results:
        by_file = defaultdict(list)
        for r in zero_results:
            by_file[r['file']].append(r)
        
        print(f"  Across {len(by_file)} files:")
        for file, results in sorted(by_file.items()):
            types = [r['record0_type'] for r in results]
            type_counter = Counter(types)
            print(f"    {file}: {len(results)} instances, types={dict(type_counter)}")
    
    print()
    print("=" * 60)
    print("VALID RANGE HYPOTHESIS")
    print("=" * 60)
    all_unique = sorted(set(index8_values))
    print(f"  All unique values: {all_unique}")
    print(f"  Range: {min(all_unique)} - {max(all_unique)}")
    print(f"  Most common: {histogram.most_common(5)}")
    
    # Hypothesis
    if 0 in all_unique and len([v for v in all_unique if v > 0 and v <= 10]) > 0:
        non_zero = [v for v in all_unique if v > 0]
        print(f"  Hypothesis: 1-based enum, range 1-{max(non_zero)}, 0 = special/disabled")
    elif all(v >= 1 for v in all_unique):
        print(f"  Hypothesis: 1-based enum, range 1-{max(all_unique)}")
    else:
        print(f"  Hypothesis: 0-based enum, range 0-{max(all_unique)}")

if __name__ == "__main__":
    main()

