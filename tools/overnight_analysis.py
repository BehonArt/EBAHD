#!/usr/bin/env python3
"""
Overnight analysis script - resumes from checkpoints and processes first 4 songs,
then continues with all remaining songs if time permits.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Import the analyze_chapter function
sys.path.insert(0, str(Path(__file__).parent))
from analyze_chapter import analyze_chapter

def main():
    print("="*70)
    print("OVERNIGHT ANALYSIS - ELITE BEAT AGENTS")
    print("="*70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    print()
    
    # First 4 songs (priority)
    first_four = [
        "analysis_out/chapters/01_walkie_talkie_man.mp4",
        "analysis_out/chapters/02_i_was_born_to_love_you.mp4",
        "analysis_out/chapters/03_sk8er_boi.mp4",
        "analysis_out/chapters/04_makes_no_difference.mp4"
    ]
    
    # All remaining songs (if we finish first 4)
    chapters_dir = Path("analysis_out/chapters")
    all_chapters = sorted(chapters_dir.glob("*.mp4")) if chapters_dir.exists() else []
    
    # Track which songs we've completed
    completed_songs = set()
    results = []
    
    # Check for existing results
    results_file = "analysis_out/overnight_analysis_results.json"
    if os.path.exists(results_file):
        try:
            with open(results_file, 'r') as f:
                existing_data = json.load(f)
                results = existing_data.get("chapters", [])
                completed_songs = {r.get("filename", "") for r in results}
                print(f"Found existing results: {len(results)} songs already analyzed")
                print(f"Resuming from checkpoint...")
        except Exception as e:
            print(f"Warning: Could not load existing results: {e}")
    
    print()
    print("="*70)
    print("PHASE 1: FIRST 4 SONGS (PRIORITY)")
    print("="*70)
    print()
    
    # Process first 4 songs
    for i, chapter_file in enumerate(first_four, 1):
        if not os.path.exists(chapter_file):
            print(f"[WARNING] {chapter_file} not found, skipping...")
            continue
        
        filename = Path(chapter_file).stem
        if filename in completed_songs:
            print(f"[SKIP] Song {i}/4: {filename} - Already completed, skipping")
            continue
        
        print(f"\n{'='*70}")
        print(f"SONG {i}/4: {filename}")
        print(f"{'='*70}")
        print(f"Time: {datetime.now().strftime('%H:%M:%S')}")
        print()
        
        try:
            result = analyze_chapter(chapter_file)
            
            if "error" not in result:
                results.append(result)
                completed_songs.add(filename)
                print(f"[OK] Song {i} complete!")
            else:
                print(f"[FAIL] Song {i} failed: {result.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"[FAIL] Song {i} crashed: {e}")
            import traceback
            traceback.print_exc()
        
        # Save progress after each song
        save_results(results, results_file)
    
    print()
    print("="*70)
    print("PHASE 1 COMPLETE!")
    print("="*70)
    print(f"Completed {len([r for r in results if Path(r.get('filename', '')).stem in [Path(f).stem for f in first_four]])} of 4 priority songs")
    print()
    
    # Phase 2: Continue with remaining songs
    print("="*70)
    print("PHASE 2: REMAINING SONGS")
    print("="*70)
    print()
    
    remaining_chapters = [f for f in all_chapters if Path(f).stem not in completed_songs]
    
    if remaining_chapters:
        print(f"Found {len(remaining_chapters)} remaining songs to analyze")
        print("Continuing analysis...")
        print()
        
        for i, chapter_file in enumerate(remaining_chapters, 1):
            filename = Path(chapter_file).stem
            song_num = filename.split('_')[0] if '_' in filename else str(i)
            
            print(f"\n{'='*70}")
            print(f"SONG {song_num}: {filename}")
            print(f"{'='*70}")
            print(f"Time: {datetime.now().strftime('%H:%M:%S')}")
            print()
            
            try:
                result = analyze_chapter(chapter_file)
                
                if "error" not in result:
                    results.append(result)
                    completed_songs.add(filename)
                    print(f"[OK] Song {song_num} complete!")
                else:
                    print(f"[FAIL] Song {song_num} failed: {result.get('error', 'Unknown error')}")
            except Exception as e:
                print(f"[FAIL] Song {song_num} crashed: {e}")
                import traceback
                traceback.print_exc()
            
            # Save progress after each song
            save_results(results, results_file)
    else:
        print("All songs already completed!")
    
    # Final summary
    print()
    print("="*70)
    print("ANALYSIS COMPLETE!")
    print("="*70)
    print(f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total songs analyzed: {len(results)}")
    print(f"Results saved to: {results_file}")
    print()
    print("Summary:")
    for result in results:
        song_name = result.get('song', 'Unknown')
        bpm = result.get('estimated_bpm', 0)
        preempt = result.get('approach_ring_preempt_ms', 0)
        print(f"  {song_name}: BPM={bpm:.1f}, Preempt={preempt:.1f}ms")


def save_results(results, output_file):
    """Save results to JSON file"""
    os.makedirs("analysis_out", exist_ok=True)
    output = {
        "analysis_date": datetime.now().strftime('%Y-%m-%d'),
        "analysis_time": datetime.now().strftime('%H:%M:%S'),
        "source_video": "reference/eba_normal__fullplaythrough.mp4",
        "total_chapters": len(results),
        "chapters": results
    }
    
    with open(output_file, "w") as f:
        json.dump(output, f, indent=2)


if __name__ == "__main__":
    main()



