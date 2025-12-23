#!/usr/bin/env python3
"""
Compare decoded SEQ data with known chart data

Uses your remaster's JSON chart as reference
"""

import sys
import json
from pathlib import Path

def load_json_chart(json_path: str):
    """Load JSON chart from remaster."""
    with open(json_path, 'r') as f:
        return json.load(f)


def compare_timings(seq_notes: list, json_notes: list):
    """Compare timing between SEQ and JSON."""
    print("="*60)
    print("TIMING COMPARISON")
    print("="*60)
    
    seq_times = [n['time'] for n in seq_notes if 'time' in n]
    json_times = [n.get('time', 0) for n in json_notes]
    
    print(f"\nSEQ notes: {len(seq_times)}")
    print(f"JSON notes: {len(json_times)}")
    
    if json_times:
        print(f"\nJSON time range: {min(json_times)} - {max(json_times)} ms")
        print(f"SEQ time range: {min(seq_times)} - {max(seq_times)} ms")
        
        # Try to find matches
        matches = 0
        for json_time in json_times[:20]:  # First 20
            # Find closest SEQ time
            closest = min(seq_times, key=lambda x: abs(x - json_time))
            if abs(closest - json_time) < 100:  # Within 100ms
                matches += 1
                print(f"  JSON {json_time}ms ≈ SEQ {closest}ms (diff: {abs(closest - json_time)}ms)")
        
        print(f"\nMatches found: {matches}/20")


def compare_positions(seq_notes: list, json_notes: list):
    """Compare positions between SEQ and JSON."""
    print("\n" + "="*60)
    print("POSITION COMPARISON")
    print("="*60)
    
    seq_coords = [(n['x'], n['y']) for n in seq_notes if 'x' in n and 'y' in n]
    json_coords = [(n.get('x', 0), n.get('y', 0)) for n in json_notes if 'x' in n and 'y' in n]
    
    print(f"\nSEQ coordinates: {len(seq_coords)}")
    print(f"JSON coordinates: {len(json_coords)}")
    
    if seq_coords and json_coords:
        print(f"\nSEQ coord range: X={min(x for x,y in seq_coords)}-{max(x for x,y in seq_coords)}, Y={min(y for x,y in seq_coords)}-{max(y for x,y in seq_coords)}")
        print(f"JSON coord range: X={min(x for x,y in json_coords)}-{max(x for x,y in json_coords)}, Y={min(y for x,y in json_coords)}-{max(y for x,y in json_coords)}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python compare_with_known_data.py <seq_decoded.json> <json_chart>")
        print("Example: python compare_with_known_data.py SS01_n_decoded.json assets/charts/eba_walkie_talkie_man_remastered.json")
        sys.exit(1)
    
    seq_json = sys.argv[1]
    json_chart = sys.argv[2]
    
    # Load SEQ decoded data
    with open(seq_json, 'r') as f:
        seq_data = json.load(f)
    
    # Load JSON chart
    json_data = load_json_chart(json_chart)
    
    print("="*60)
    print("SEQ vs JSON CHART COMPARISON")
    print("="*60)
    
    seq_notes = seq_data.get('notes', [])
    json_notes = json_data.get('notes', [])
    
    compare_timings(seq_notes, json_notes)
    compare_positions(seq_notes, json_notes)


if __name__ == '__main__':
    main()

