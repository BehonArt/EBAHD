import json
import sys
import numpy as np
from collections import defaultdict

checkpoint_file = sys.argv[1] if len(sys.argv) > 1 else "analysis_out/01_walkie_talkie_man_checkpoint.json"

print("="*70)
print("CHECKPOINT DATA ANALYSIS")
print("="*70)

with open(checkpoint_file, 'r') as f:
    data = json.load(f)

# Basic stats
total_frames = data.get('total_frames', 0)
last_frame = data.get('last_frame', 0)
progress_pct = (last_frame / total_frames * 100) if total_frames > 0 else 0
video_time = data.get('video_time_sec', 0)
fps = data.get('fps', 60.0)

print(f"\n[PROGRESS]")
print(f"  Frames processed: {last_frame:,}/{total_frames:,} ({progress_pct:.1f}%)")
print(f"  Video time analyzed: {video_time:.1f}s ({video_time/60:.1f} minutes)")
print(f"  Video FPS: {fps:.1f}")

# Ring measurements analysis
ring_measurements = data.get('ring_measurements', [])
print(f"\n[RING MEASUREMENTS]")
print(f"  Total samples: {len(ring_measurements):,}")

if len(ring_measurements) > 0:
    radii = [r['radius_px'] for r in ring_measurements]
    times = [r['time_sec'] for r in ring_measurements]
    
    print(f"  Radius range: {min(radii)}px - {max(radii)}px")
    print(f"  Average radius: {np.mean(radii):.1f}px")
    print(f"  Median radius: {np.median(radii):.1f}px")
    print(f"  Time span: {min(times):.1f}s - {max(times):.1f}s")
    
    # Find shrinking sequences
    shrinking_sequences = []
    current_sequence = []
    
    for i, measurement in enumerate(ring_measurements):
        if not current_sequence:
            current_sequence = [measurement]
        else:
            if measurement['radius_px'] < current_sequence[-1]['radius_px']:
                current_sequence.append(measurement)
            else:
                if len(current_sequence) > 2:
                    shrinking_sequences.append(current_sequence)
                current_sequence = [measurement]
    
    if len(current_sequence) > 2:
        shrinking_sequences.append(current_sequence)
    
    print(f"  Shrinking sequences detected: {len(shrinking_sequences)}")
    
    if len(shrinking_sequences) > 0:
        preempt_times = []
        for seq in shrinking_sequences:
            if len(seq) >= 3:
                time_span = seq[-1]['time_sec'] - seq[0]['time_sec']
                if 0.1 < time_span < 5.0:
                    preempt_times.append(time_span)
        
        if preempt_times:
            avg_preempt = np.mean(preempt_times)
            print(f"  Average approach ring preempt: {avg_preempt*1000:.1f}ms")
            print(f"  Preempt range: {min(preempt_times)*1000:.1f}ms - {max(preempt_times)*1000:.1f}ms")
    
    # Analyze ring positions
    positions = [(r['x'], r['y']) for r in ring_measurements]
    unique_positions = len(set(positions))
    print(f"  Unique note positions: {unique_positions}")
    
    # Position frequency
    position_counts = defaultdict(int)
    for pos in positions:
        position_counts[pos] += 1
    
    if position_counts:
        most_common = max(position_counts.items(), key=lambda x: x[1])
        print(f"  Most common position: ({most_common[0][0]}, {most_common[0][1]}) - {most_common[1]} occurrences")

# Note hit analysis
note_hit_times = data.get('note_hit_times', [])
print(f"\n[NOTE HITS]")
print(f"  Total hits detected: {len(note_hit_times)}")

if len(note_hit_times) > 1:
    intervals = []
    for i in range(1, len(note_hit_times)):
        interval = note_hit_times[i] - note_hit_times[i-1]
        if 0.05 < interval < 5.0:  # Reasonable intervals
            intervals.append(interval)
    
    if intervals:
        avg_interval = np.mean(intervals)
        median_interval = np.median(intervals)
        min_interval = min(intervals)
        max_interval = max(intervals)
        
        print(f"  Average interval: {avg_interval:.3f}s ({60/avg_interval:.1f} hits/min)")
        print(f"  Median interval: {median_interval:.3f}s")
        print(f"  Interval range: {min_interval:.3f}s - {max_interval:.3f}s")
        
        # Estimate BPM from intervals
        if avg_interval > 0:
            estimated_bpm = 60.0 / avg_interval
            print(f"  Estimated BPM (from intervals): {estimated_bpm:.1f}")
    
    # Hit density
    if video_time > 0:
        hits_per_sec = len(note_hit_times) / video_time
        print(f"  Hit density: {hits_per_sec:.2f} hits/second")
        print(f"  Estimated total hits (if pattern continues): {int(len(note_hit_times) / video_time * (total_frames / fps))}")

# Time distribution
if len(ring_measurements) > 0:
    times = [r['time_sec'] for r in ring_measurements]
    time_distribution = {
        '0-30s': sum(1 for t in times if 0 <= t < 30),
        '30-60s': sum(1 for t in times if 30 <= t < 60),
        '60-90s': sum(1 for t in times if 60 <= t < 90),
        '90-120s': sum(1 for t in times if 90 <= t < 120),
        '120-150s': sum(1 for t in times if 120 <= t < 150),
        '150-180s': sum(1 for t in times if 180 <= t < 180),
        '180+': sum(1 for t in times if t >= 180),
    }
    
    print(f"\n[TIME DISTRIBUTION]")
    for period, count in time_distribution.items():
        if count > 0:
            pct = (count / len(times)) * 100
            print(f"  {period}: {count:,} samples ({pct:.1f}%)")

# Radius distribution
if len(ring_measurements) > 0:
    radii = [r['radius_px'] for r in ring_measurements]
    radius_distribution = {
        '100-120px': sum(1 for r in radii if 100 <= r <= 120),
        '80-100px': sum(1 for r in radii if 80 <= r < 100),
        '60-80px': sum(1 for r in radii if 60 <= r < 80),
        '40-60px': sum(1 for r in radii if 40 <= r < 60),
        '<40px': sum(1 for r in radii if r < 40),
    }
    
    print(f"\n[RADIUS DISTRIBUTION]")
    for range_name, count in radius_distribution.items():
        if count > 0:
            pct = (count / len(radii)) * 100
            print(f"  {range_name}: {count:,} samples ({pct:.1f}%)")

print("\n" + "="*70)
print("ANALYSIS COMPLETE")
print("="*70)






