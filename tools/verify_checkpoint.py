import json
import sys

checkpoint_file = sys.argv[1] if len(sys.argv) > 1 else "analysis_out/01_walkie_talkie_man_checkpoint.json"

try:
    with open(checkpoint_file, 'r') as f:
        data = json.load(f)
    
    print("[OK] Checkpoint file is valid JSON")
    print(f"  Last frame: {data.get('last_frame', 0)}/{data.get('total_frames', 0)}")
    print(f"  Progress: {data.get('last_frame', 0)/data.get('total_frames', 1)*100:.1f}%")
    print(f"  Ring measurements: {len(data.get('ring_measurements', []))}")
    print(f"  Note hits detected: {len(data.get('note_hit_times', []))}")
    print(f"  Video time: {data.get('video_time_sec', 0):.1f}s")
    print(f"  Real time elapsed: {data.get('elapsed_real_time_sec', 0)/60:.1f} minutes")
    
    # Check for corruption indicators
    if data.get('last_frame', 0) > data.get('total_frames', 0):
        print("  [WARNING] last_frame exceeds total_frames!")
        sys.exit(1)
    
    if len(data.get('ring_measurements', [])) == 0 and data.get('last_frame', 0) > 100:
        print("  [WARNING] No ring measurements but significant progress!")
        sys.exit(1)
    
    print("  [OK] No corruption detected")
    sys.exit(0)
    
except json.JSONDecodeError as e:
    print(f"[ERROR] Checkpoint file is corrupted (invalid JSON): {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Error reading checkpoint: {e}")
    sys.exit(1)

