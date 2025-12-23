import argparse
import json
import os
from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np


@dataclass
class Segment:
    name: str
    start_sec: float
    end_sec: float


def parse_timecode(tc: str) -> float:
    parts = tc.split(":")
    parts = [int(p) for p in parts]
    if len(parts) == 3:
        h, m, s = parts
        return h * 3600 + m * 60 + s
    if len(parts) == 2:
        m, s = parts
        return m * 60 + s
    if len(parts) == 1:
        return float(parts[0])
    raise ValueError(f"Invalid timecode: {tc}")


def load_segments(defaults: bool, segments_json: str | None) -> List[Segment]:
    if segments_json:
        spec = json.loads(segments_json)
        out: List[Segment] = []
        for item in spec:
            out.append(
                Segment(
                    name=item["name"],
                    start_sec=parse_timecode(item["start"]),
                    end_sec=parse_timecode(item["end"]),
                )
            )
        return out
    if defaults:
        # Defaults from the user's provided Normal playlist
        return [
            Segment("Walkie Talkie Man", 0.0, 2 * 60 + 43),
            Segment("I Was Born to Love You", 2 * 60 + 44, 5 * 60 + 31),
            Segment("Sk8er Boi", 5 * 60 + 44, 8 * 60 + 26),
            Segment("Makes No Difference", 8 * 60 + 29, 11 * 60 + 15),
        ]
    return []


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def detect_primary_circles(gray: np.ndarray) -> List[Tuple[int, int, int]]:
    # Light pre-processing for ring detection
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)
    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=40,
        param1=150,
        param2=30,
        minRadius=10,
        maxRadius=180,
    )
    if circles is None:
        return []
    circles = np.uint16(np.around(circles[0]))
    return [(int(x), int(y), int(r)) for (x, y, r) in circles]


def analyze_segment(
    cap: cv2.VideoCapture,
    fps: float,
    segment: Segment,
    output_dir: str,
) -> dict:
    start_frame = int(segment.start_sec * fps)
    end_frame = int(segment.end_sec * fps)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

    ring_samples: List[Tuple[float, float]] = []  # (time_sec, radius_px)
    slider_motion_samples: List[Tuple[float, float]] = []  # (time_sec, speed_px_per_sec)

    # Optical flow for slider ball motion (very approximate without masking)
    prev_gray = None
    prev_pts = None

    # Process sparsely to reduce runtime; we’ll still get good trends
    stride = max(1, int(fps // 10))  # ~10 samples/sec

    for frame_idx in range(start_frame, end_frame, stride):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ok, frame = cap.read()
        if not ok:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Circle detection for approach ring radius trend
        circles = detect_primary_circles(gray)
        if circles:
            # Heuristic: pick the largest circle on screen (often the approach ring)
            x, y, r = max(circles, key=lambda c: c[2])
            t = frame_idx / fps
            ring_samples.append((t, float(r)))

        # Pyramidal LK optical flow as a coarse proxy for slider ball speed
        if prev_gray is None:
            prev_gray = gray
            prev_pts = cv2.goodFeaturesToTrack(prev_gray, maxCorners=200, qualityLevel=0.01, minDistance=8)
        else:
            pts_prev = prev_pts
            pts_curr, st, err = cv2.calcOpticalFlowPyrLK(prev_gray, gray, pts_prev, None)
            if pts_curr is not None and pts_prev is not None:
                good_prev = pts_prev[st.flatten() == 1]
                good_curr = pts_curr[st.flatten() == 1]
                if len(good_prev) > 0:
                    disp = good_curr - good_prev
                    dists = np.linalg.norm(disp, axis=2)
                    # Use a robust median to mitigate camera/static HUD
                    px_per_frame = float(np.median(dists))
                    speed = px_per_frame * fps
                    t = frame_idx / fps
                    slider_motion_samples.append((t, speed))
            prev_gray = gray
            prev_pts = cv2.goodFeaturesToTrack(prev_gray, maxCorners=200, qualityLevel=0.01, minDistance=8)

    # Summaries per segment
    def summarize_series(series: List[Tuple[float, float]]):
        if not series:
            return {
                "count": 0,
                "min": None,
                "max": None,
                "median": None,
                "p10": None,
                "p90": None,
            }
        vals = np.array([v for _, v in series], dtype=np.float32)
        return {
            "count": int(vals.size),
            "min": float(np.min(vals)),
            "max": float(np.max(vals)),
            "median": float(np.median(vals)),
            "p10": float(np.percentile(vals, 10)),
            "p90": float(np.percentile(vals, 90)),
        }

    seg_out = {
        "segment": segment.name,
        "start_sec": segment.start_sec,
        "end_sec": segment.end_sec,
        "ring_radius_px_summary": summarize_series(ring_samples),
        "slider_speed_px_per_sec_summary": summarize_series(slider_motion_samples),
    }

    # Raw traces for deeper inspection
    ensure_dir(output_dir)
    np.savetxt(
        os.path.join(output_dir, f"{segment.name.replace(' ', '_')}_ring_samples.csv"),
        np.array(ring_samples, dtype=np.float32),
        delimiter=",",
        header="time_sec,radius_px",
        comments="",
    )
    np.savetxt(
        os.path.join(output_dir, f"{segment.name.replace(' ', '_')}_slider_speed.csv"),
        np.array(slider_motion_samples, dtype=np.float32),
        delimiter=",",
        header="time_sec,speed_px_per_sec",
        comments="",
    )

    return seg_out


def main():
    parser = argparse.ArgumentParser(description="Analyze EBA bottom-screen HUD and note timing from video")
    parser.add_argument("--video", required=True, help="Path to the local video file (bottom screen only)")
    parser.add_argument("--out", default="analysis_out", help="Output folder for CSV and JSON summaries")
    parser.add_argument("--segments", default=None, help="Optional JSON array of {name,start,end} timecodes")
    parser.add_argument("--use-default-segments", action="store_true", help="Use the four Normal segments provided by the user")
    args = parser.parse_args()

    if not os.path.isfile(args.video):
        raise SystemExit(f"Video not found: {args.video}")

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"Failed to open video: {args.video}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration_sec = total_frames / fps if total_frames else None

    segments = load_segments(args.use_default_segments, args.segments)
    if not segments:
        # If not provided, analyze the full clip as one segment
        segments = [Segment("Full Video", 0.0, duration_sec if duration_sec else 0.0)]

    summaries = {
        "video": os.path.abspath(args.video),
        "fps": fps,
        "total_frames": total_frames,
        "duration_sec": duration_sec,
        "notes": "Bottom-screen only: life bar and phrase grades not visible; this analysis focuses on approach ring radius trends and slider-like motion magnitudes.",
        "segments": [],
    }

    ensure_dir(args.out)
    for seg in segments:
        summaries["segments"].append(analyze_segment(cap, fps, seg, args.out))

    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summaries, f, indent=2)

    print("Analysis complete. Summary written to:", os.path.join(args.out, "summary.json"))


if __name__ == "__main__":
    main()



