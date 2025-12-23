#!/usr/bin/env python3
"""
Compare reference BPM data with analysis results and game hardcoded values.
Helps validate analysis accuracy and identify discrepancies.
"""

import json
import os
from pathlib import Path

def load_reference_bpm():
    """Load reference BPM data from external sources"""
    ref_file = Path("reference/song_bpm_reference.json")
    if not ref_file.exists():
        return {}
    
    with open(ref_file, 'r') as f:
        data = json.load(f)
    
    # Create lookup dict by song name
    lookup = {}
    for song in data.get("songs", []):
        song_name = song.get("song_name", "").lower()
        if song_name and song.get("reference_bpm"):
            lookup[song_name] = {
                "bpm": song["reference_bpm"],
                "artist": song.get("artist", ""),
                "source_url": song.get("source_url", "")
            }
    return lookup

def load_game_bpm():
    """Load BPM values from game code"""
    # These are hardcoded in GameplayManager.cpp
    # Updated to match reference BPM values from songbpm.com
    return {
        "walkie talkie man": 141.0,
        "i was born to love you": 139.0,
        "sk8er boi": 150.0,
        "makes no difference": 108.0
    }

def load_analysis_results():
    """Load BPM values from video analysis"""
    results_file = Path("analysis_out/overnight_analysis_results.json")
    if not results_file.exists():
        return {}
    
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    lookup = {}
    for chapter in data.get("chapters", []):
        song_name = chapter.get("song", "").lower()
        if song_name:
            lookup[song_name] = {
                "bpm": chapter.get("estimated_bpm", 0),
                "duration_sec": chapter.get("duration_sec", 0),
                "note_hits": chapter.get("note_hits_detected", 0)
            }
    return lookup

def compare_bpm_data():
    """Compare all three sources of BPM data"""
    import sys
    # Fix encoding for Windows console
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    ref_bpm = load_reference_bpm()
    game_bpm = load_game_bpm()
    analysis_bpm = load_analysis_results()
    
    print("="*80)
    print("BPM DATA COMPARISON")
    print("="*80)
    print()
    
    # Get all unique song names
    all_songs = set()
    all_songs.update(ref_bpm.keys())
    all_songs.update(game_bpm.keys())
    all_songs.update(analysis_bpm.keys())
    
    if not all_songs:
        print("No BPM data found. Please:")
        print("1. Fill in reference/song_bpm_reference.json with external BPM data")
        print("2. Run video analysis to get estimated BPMs")
        return
    
    # Sort songs for consistent output
    sorted_songs = sorted(all_songs)
    
    print(f"{'Song':<30} {'Reference':<12} {'Game Code':<12} {'Analysis':<12} {'Status':<20}")
    print("-"*80)
    
    for song in sorted_songs:
        ref = ref_bpm.get(song, {}).get("bpm") if song in ref_bpm else None
        game = game_bpm.get(song)
        analysis = analysis_bpm.get(song, {}).get("bpm") if song in analysis_bpm else None
        
        # Format values
        ref_str = f"{ref:.1f}" if ref else "N/A"
        game_str = f"{game:.1f}" if game else "N/A"
        analysis_str = f"{analysis:.1f}" if analysis else "N/A"
        
        # Determine status
        status = "OK"
        if ref and game:
            diff = abs(ref - game)
            if diff > 5:
                status = f"WARNING: Game off by {diff:.1f}"
        if ref and analysis:
            diff = abs(ref - analysis)
            if diff > 10:
                status = f"WARNING: Analysis off by {diff:.1f}"
        if not ref:
            status = "Need reference"
        
        print(f"{song[:29]:<30} {ref_str:<12} {game_str:<12} {analysis_str:<12} {status:<20}")
    
    print()
    print("="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    print()
    
    # Generate recommendations
    recommendations = []
    
    for song in sorted_songs:
        ref = ref_bpm.get(song, {}).get("bpm") if song in ref_bpm else None
        game = game_bpm.get(song)
        analysis = analysis_bpm.get(song, {}).get("bpm") if song in analysis_bpm else None
        
        if ref and game:
            diff = abs(ref - game)
            if diff > 5:
                recommendations.append(f"[!] {song.title()}: Game BPM ({game:.1f}) differs from reference ({ref:.1f}) by {diff:.1f} BPM. Consider updating GameplayManager.cpp")
        
        if ref and analysis:
            diff = abs(ref - analysis)
            if diff > 10:
                recommendations.append(f"[!] {song.title()}: Analysis BPM ({analysis:.1f}) differs from reference ({ref:.1f}) by {diff:.1f} BPM. May need to refine BPM estimation algorithm")
        
        if not ref:
            recommendations.append(f"[?] {song.title()}: Missing reference BPM data. Please add to reference/song_bpm_reference.json")
    
    if recommendations:
        for rec in recommendations:
            print(rec)
    else:
        print("[OK] All BPM values are consistent!")
    
    print()
    print("="*80)
    print("DETAILED COMPARISON")
    print("="*80)
    print()
    
    # Detailed comparison for songs with all three sources
    for song in sorted_songs:
        ref = ref_bpm.get(song, {}).get("bpm") if song in ref_bpm else None
        game = game_bpm.get(song)
        analysis = analysis_bpm.get(song, {}).get("bpm") if song in analysis_bpm else None
        
        if ref and (game or analysis):
            print(f"\n{song.title()}:")
            print(f"  Reference BPM: {ref:.1f} (from external source)")
            if game:
                diff = ref - game
                pct = (diff / ref) * 100
                print(f"  Game BPM: {game:.1f} (difference: {diff:+.1f} BPM, {pct:+.1f}%)")
            if analysis:
                diff = ref - analysis
                pct = (diff / ref) * 100
                print(f"  Analysis BPM: {analysis:.1f} (difference: {diff:+.1f} BPM, {pct:+.1f}%)")

if __name__ == "__main__":
    compare_bpm_data()



