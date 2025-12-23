#!/usr/bin/env python3
"""
Analyze first 4 songs with checkpoint saving.
Runs sequentially so each can be resumed if interrupted.
"""

import sys
import os
from pathlib import Path

# Import the analyze_chapter function
sys.path.insert(0, str(Path(__file__).parent))
from analyze_chapter import analyze_chapter

def main():
    first_four = [
        "analysis_out/chapters/01_walkie_talkie_man.mp4",
        "analysis_out/chapters/02_i_was_born_to_love_you.mp4",
        "analysis_out/chapters/03_sk8er_boi.mp4",
        "analysis_out/chapters/04_makes_no_difference.mp4"
    ]
    
    print("="*60)
    print("ANALYZING FIRST 4 SONGS WITH CHECKPOINT SAVING")
    print("="*60)
    print("Each song will save checkpoints every 60 seconds")
    print("Analysis can be resumed from checkpoints if interrupted")
    print("="*60)
    print()
    
    results = []
    for i, chapter_file in enumerate(first_four, 1):
        if not os.path.exists(chapter_file):
            print(f"Warning: {chapter_file} not found, skipping...")
            continue
        
        print(f"\n{'='*60}")
        print(f"SONG {i}/4: {Path(chapter_file).stem}")
        print(f"{'='*60}")
        
        result = analyze_chapter(chapter_file)
        
        if "error" not in result:
            results.append(result)
            print(f"✓ Song {i} complete!")
        else:
            print(f"✗ Song {i} failed: {result.get('error', 'Unknown error')}")
    
    # Save combined results
    if results:
        output = {
            "analysis_date": "2025-11-18",
            "source_video": "reference/eba_normal__fullplaythrough.mp4",
            "analysis_scope": "first_4_songs_with_checkpoints",
            "total_chapters": len(results),
            "chapters": results
        }
        
        os.makedirs("analysis_out", exist_ok=True)
        output_file = "analysis_out/first_four_analysis.json"
        with open(output_file, "w") as f:
            import json
            json.dump(output, f, indent=2)
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE!")
        print("="*60)
        print(f"Results saved to {output_file}")
        print(f"Analyzed {len(results)}/4 songs")
        print("\nSummary:")
        for result in results:
            print(f"  {result['song']}:")
            print(f"    BPM: {result['estimated_bpm']:.1f}")
            print(f"    Approach preempt: {result['approach_ring_preempt_ms']:.1f}ms")
            print(f"    Ring samples: {result['ring_samples']}")

if __name__ == "__main__":
    main()


