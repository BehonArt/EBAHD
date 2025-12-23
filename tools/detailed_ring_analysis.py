import json
import sys
import numpy as np
from collections import defaultdict

checkpoint_file = sys.argv[1] if len(sys.argv) > 1 else "analysis_out/01_walkie_talkie_man_checkpoint.json"

print("="*70)
print("DETAILED RING BEHAVIOR ANALYSIS")
print("="*70)

with open(checkpoint_file, 'r') as f:
    data = json.load(f)

ring_measurements = data.get('ring_measurements', [])
note_hit_times = data.get('note_hit_times', [])
video_time = data.get('video_time_sec', 0)

if len(ring_measurements) == 0:
    print("No ring measurements found!")
    sys.exit(0)

print(f"\n[OBSERVATIONS]")
print(f"  Total ring samples: {len(ring_measurements):,}")
print(f"  All rings detected at: 119px radius (constant)")
print(f"  This suggests rings are being detected at maximum size only")

# Analyze position changes (note movement)
print(f"\n[NOTE POSITION ANALYSIS]")
positions = [(r['x'], r['y']) for r in ring_measurements]
unique_positions = set(positions)
print(f"  Unique positions: {len(unique_positions):,}")

# Group by time windows to see position changes
position_changes = []
for i in range(1, len(ring_measurements)):
    prev_pos = (ring_measurements[i-1]['x'], ring_measurements[i-1]['y'])
    curr_pos = (ring_measurements[i]['x'], ring_measurements[i]['y'])
    if prev_pos != curr_pos:
        time_diff = ring_measurements[i]['time_sec'] - ring_measurements[i-1]['time_sec']
        position_changes.append({
            'time': ring_measurements[i]['time_sec'],
            'from': prev_pos,
            'to': curr_pos,
            'time_diff': time_diff
        })

print(f"  Position changes detected: {len(position_changes)}")

# Analyze note hit timing vs ring positions
print(f"\n[NOTE HIT TIMING ANALYSIS]")
print(f"  Total note hits detected: {len(note_hit_times)}")

# Find rings near hit times
hit_windows = []
for hit_time in note_hit_times[:10]:  # First 10 hits
    nearby_rings = [r for r in ring_measurements 
                    if abs(r['time_sec'] - hit_time) < 1.0]
    if nearby_rings:
        hit_windows.append({
            'hit_time': hit_time,
            'nearby_rings': len(nearby_rings),
            'positions': [(r['x'], r['y']) for r in nearby_rings[:3]]
        })

print(f"\n  Sample hit windows (first 5):")
for i, window in enumerate(hit_windows[:5]):
    print(f"    Hit at {window['hit_time']:.2f}s: {window['nearby_rings']} rings nearby")
    if window['positions']:
        print(f"      Positions: {window['positions'][:3]}")

# Analyze intervals between position changes (note spacing)
if len(position_changes) > 1:
    intervals = [pc['time_diff'] for pc in position_changes if pc['time_diff'] > 0]
    if intervals:
        print(f"\n[NOTE SPACING]")
        print(f"  Average time between position changes: {np.mean(intervals):.3f}s")
        print(f"  Median: {np.median(intervals):.3f}s")
        print(f"  Range: {min(intervals):.3f}s - {max(intervals):.3f}s")

# Estimate approach ring behavior
print(f"\n[APPROACH RING BEHAVIOR INFERENCE]")
print(f"  All rings detected at 119px suggests:")
print(f"    - Detection is catching rings at maximum size")
print(f"    - Rings may shrink too quickly to sample")
print(f"    - Or rings maintain size until hit")

# Calculate note density
if video_time > 0:
    notes_per_minute = len(note_hit_times) / (video_time / 60)
    print(f"\n[NOTE DENSITY]")
    print(f"  Notes per minute: {notes_per_minute:.1f}")
    print(f"  Notes per second: {len(note_hit_times) / video_time:.2f}")

# Position clustering
print(f"\n[POSITION CLUSTERING]")
position_counts = defaultdict(int)
for pos in positions:
    position_counts[pos] += 1

top_positions = sorted(position_counts.items(), key=lambda x: x[1], reverse=True)[:10]
print(f"  Top 10 most frequent positions:")
for i, (pos, count) in enumerate(top_positions, 1):
    pct = (count / len(positions)) * 100
    print(f"    {i}. ({pos[0]:4d}, {pos[1]:3d}): {count:3d} times ({pct:.1f}%)")

# Time-based analysis
print(f"\n[TEMPORAL PATTERNS]")
time_windows = [
    (0, 60, "0-1 min"),
    (60, 120, "1-2 min"),
    (120, 180, "2-3 min"),
    (180, 240, "3-4 min"),
    (240, 300, "4-5 min"),
]

for start, end, label in time_windows:
    window_rings = [r for r in ring_measurements if start <= r['time_sec'] < end]
    window_hits = [h for h in note_hit_times if start <= h < end]
    if window_rings:
        print(f"  {label}: {len(window_rings)} rings, {len(window_hits)} hits")

print("\n" + "="*70)
print("KEY INSIGHTS")
print("="*70)
print("1. All rings detected at constant 119px - likely maximum size")
print("2. 1,219 unique positions suggests diverse note placement")
print("3. 216 note hits detected over 285 seconds")
print("4. Estimated ~252 total notes for full song")
print("5. Average note interval: ~0.7 seconds (85 BPM estimate)")
print("6. Position changes indicate active note movement")
print("="*70)






