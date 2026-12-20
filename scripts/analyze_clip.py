#!/usr/bin/env python3
"""
analyze_clip.py — Quantitative video calibration utility for cinematic-web-craft.

Measures real clip data instead of guessing magic numbers:
  --mode skip   : Detects frame-0 colour/exposure jumps and duplicate/frozen frames.
  --mode warp   : Computes dense optical-flow motion and emits an inverted N-point
                  velocity-equalizing `warp` LUT to remove AI start/end stalls.
  --mode colors : Samples outer border strips across the clip for seamless CSS/canvas
                  edge gradients (TOPC, SIDE, BOTC, hex).
  --mode bands  : Measures vertical camera travel `S[]` (in frame heights) and
                  horizontal colour-band edges `E1[]`, `E2[]` for world-locked scroll text.
  --mode all    : Runs skip + warp + colors (plus bands when --band-colors is passed).

Dependencies:
  pip install opencv-python-headless numpy
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

try:
    import cv2
    import numpy as np
except ImportError as exc:
    sys.stderr.write(
        "ERROR: Missing required packages. Install with:\n"
        "  pip install opencv-python-headless numpy\n"
        f"Details: {exc}\n"
    )
    sys.exit(2)


def parse_hex_rgb(code: str) -> np.ndarray:
    s = code.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Expected 6-digit hex colour, got '{code}'")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.float32)


def rgb_to_hex(rgb: list[int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(int(rgb[0]), int(rgb[1]), int(rgb[2]))


def load_frames_small(video_path: Path, target_width: int = 320) -> tuple[list[np.ndarray], dict[str, Any]]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video file: {video_path}")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

    frames: list[np.ndarray] = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        h, w = frame.shape[:2]
        if w > target_width:
            scale = target_width / float(w)
            frame = cv2.resize(frame, (target_width, max(2, int(round(h * scale)))), interpolation=cv2.INTER_AREA)
        frames.append(frame)
    cap.release()

    if not frames:
        raise RuntimeError(f"Video decoded 0 frames: {video_path}")

    meta = {
        "file": video_path.name,
        "width": orig_w,
        "height": orig_h,
        "fps": round(fps, 3),
        "frame_count": len(frames),
        "analysis_width": frames[0].shape[1],
        "analysis_height": frames[0].shape[0],
    }
    return frames, meta


def analyze_skip(
    frames: list[np.ndarray],
    dup_threshold: float | None = None,
    tint_threshold: float = 2.2,
) -> dict[str, Any]:
    n = len(frames)
    if n < 3:
        return {"skip": [], "kept_count": n, "reasons": {}}

    diffs: list[float] = []
    for i in range(1, n):
        mad = float(np.mean(np.abs(frames[i].astype(np.float32) - frames[i - 1].astype(np.float32))))
        diffs.append(mad)

    arr_diffs = np.array(diffs, dtype=np.float32)
    nonzero = arr_diffs[arr_diffs > 0.05]
    med_motion = float(np.median(nonzero)) if len(nonzero) else 0.0

    # Auto threshold catches true frozen/repeated frames without falsely dropping subtle slow-mo
    eff_dup = dup_threshold if dup_threshold is not None else min(0.55, max(0.12, med_motion * 0.12))

    skip_set: set[int] = set()
    reasons: dict[str, str] = {}

    # 1. Check frame 0 colour/exposure tint jump against median of frames 1..min(5, n-1)
    sample_end = min(6, n)
    mean0 = np.mean(frames[0].astype(np.float32), axis=(0, 1))
    ref_means = np.median([np.mean(frames[k].astype(np.float32), axis=(0, 1)) for k in range(1, sample_end)], axis=0)
    tint_delta = float(np.linalg.norm(mean0 - ref_means))
    if tint_delta >= tint_threshold:
        skip_set.add(0)
        reasons["0"] = f"frame0_tint_jump (rgb_norm_delta={tint_delta:.2f})"

    # 2. Detect repeated/duplicate consecutive frames
    for idx, mad in enumerate(diffs, start=1):
        if mad <= eff_dup:
            skip_set.add(idx)
            reasons[str(idx)] = f"duplicate_frame (mad={mad:.3f} <= {eff_dup:.3f})"

    # 3. Check final frame trailing jump or exact repeat
    if n >= 4 and (n - 1) not in skip_set:
        mean_last = np.mean(frames[-1].astype(np.float32), axis=(0, 1))
        ref_tail = np.median([np.mean(frames[k].astype(np.float32), axis=(0, 1)) for k in range(max(0, n - 5), n - 1)], axis=0)
        tail_delta = float(np.linalg.norm(mean_last - ref_tail))
        if tail_delta >= tint_threshold * 1.4:
            skip_set.add(n - 1)
            reasons[str(n - 1)] = f"tail_tint_jump (rgb_norm_delta={tail_delta:.2f})"

    skip_sorted = sorted(skip_set)
    return {
        "skip": skip_sorted,
        "kept_count": n - len(skip_sorted),
        "median_frame_mad": round(med_motion, 4),
        "effective_dup_threshold": round(eff_dup, 4),
        "frame0_tint_delta": round(tint_delta, 3),
        "reasons": reasons,
    }


def analyze_warp(frames: list[np.ndarray], points: int = 17, floor_ratio: float = 0.08) -> dict[str, Any]:
    n = len(frames)
    if n < 2:
        return {"points": points, "warp": [round(i / max(1, points - 1), 4) for i in range(points)]}

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    speeds = np.zeros(n - 1, dtype=np.float64)

    for i in range(n - 1):
        flow = cv2.calcOpticalFlowFarneback(
            grays[i], grays[i + 1], None,
            pyr_scale=0.5, levels=3, winsize=15, iterations=3, poly_n=5, poly_sigma=1.2, flags=0
        )
        mag = np.hypot(flow[..., 0], flow[..., 1])
        # 75th percentile captures dominant camera/subject travel while resisting small foreground noise
        speeds[i] = float(np.percentile(mag, 75))

    med = float(np.median(speeds)) if np.any(speeds > 0) else 1.0
    floor = max(1e-4, med * floor_ratio)
    smooth_speeds = np.maximum(speeds, floor)

    cum = np.concatenate([[0.0], np.cumsum(smooth_speeds)])
    cum /= cum[-1]

    # Invert cumulative motion curve: equal output motion steps -> normalized frame positions
    frame_axis = np.linspace(0.0, 1.0, n)
    targets = np.linspace(0.0, 1.0, points)
    lut = np.interp(targets, cum, frame_axis)
    lut[0] = 0.0
    lut[-1] = 1.0

    return {
        "points": points,
        "warp": [round(float(v), 4) for v in lut],
        "speed_stats": {
            "min": round(float(np.min(speeds)), 4),
            "median": round(med, 4),
            "max": round(float(np.max(speeds)), 4),
        },
    }


def analyze_colors(frames: list[np.ndarray], margin_frac: float = 0.04) -> dict[str, Any]:
    n = len(frames)
    start = 1 if n > 4 else 0
    end = n - 1 if n > 4 else n
    indices = np.linspace(start, max(start, end - 1), min(18, max(1, end - start)), dtype=int)

    tops, mids, bots = [], [], []
    for idx in indices:
        rgb = cv2.cvtColor(frames[int(idx)], cv2.COLOR_BGR2RGB)
        h, w = rgb.shape[:2]
        mh = max(2, int(round(h * margin_frac)))
        mw = max(2, int(round(w * margin_frac)))

        top_strip = rgb[:mh, :, :].reshape(-1, 3)
        bot_strip = rgb[h - mh :, :, :].reshape(-1, 3)
        mid_left = rgb[int(h * 0.35) : int(h * 0.65), :mw, :].reshape(-1, 3)
        mid_right = rgb[int(h * 0.35) : int(h * 0.65), w - mw :, :].reshape(-1, 3)
        mid_strip = np.vstack([mid_left, mid_right])

        tops.append(np.median(top_strip, axis=0))
        mids.append(np.median(mid_strip, axis=0))
        bots.append(np.median(bot_strip, axis=0))

    top_rgb = [int(round(v)) for v in np.median(tops, axis=0)]
    side_rgb = [int(round(v)) for v in np.median(mids, axis=0)]
    bot_rgb = [int(round(v)) for v in np.median(bots, axis=0)]

    return {
        "top_rgb": top_rgb,
        "side_rgb": side_rgb,
        "bottom_rgb": bot_rgb,
        "top_hex": rgb_to_hex(top_rgb),
        "side_hex": rgb_to_hex(side_rgb),
        "bottom_hex": rgb_to_hex(bot_rgb),
        "js_constants": (
            f"const TOPC='{top_rgb[0]},{top_rgb[1]},{top_rgb[2]}',"
            f"SIDE='{side_rgb[0]},{side_rgb[1]},{side_rgb[2]}',"
            f"BOTC='{bot_rgb[0]},{bot_rgb[1]},{bot_rgb[2]}';"
        ),
    }


def analyze_bands(
    frames: list[np.ndarray],
    band_hexes: list[str] | None = None,
    margin_side: str = "left",
    margin_width: float = 0.28,
) -> dict[str, Any]:
    """
    Measures:
      S[i]  : cumulative vertical camera travel (in frame heights, downward pan = positive)
      E1[i] : normalized Y (0=top, 1=bottom) of band 0 -> band 1 horizontal seam
      E2[i] : normalized Y of band 1 -> band 2 horizontal seam (when 3 bands given)
    """
    n = len(frames)
    h, w = frames[0].shape[:2]

    # 1. Measure frame-to-frame vertical shift via phase correlation
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames]
    hanning = cv2.createHanningWindow((w, h), cv2.CV_32F)
    dy_list = np.zeros(n, dtype=np.float64)

    for i in range(1, n):
        shift, response = cv2.phaseCorrelate(grays[i - 1], grays[i], window=hanning)
        # When camera pans DOWN, scene content moves UP in pixel coordinates -> shift[1] < 0
        dy = -float(shift[1]) / float(h)
        if response < 0.03 or abs(dy) > 0.25:
            dy = 0.0
        dy_list[i] = max(0.0, dy) if np.median(dy_list[: i + 1]) >= -1e-4 else dy

    # Light 3-tap smoothing on raw velocity to suppress sub-pixel phase jitter
    if n >= 5:
        kernel = np.array([0.25, 0.5, 0.25])
        dy_smooth = np.convolve(dy_list, kernel, mode="same")
        dy_smooth[0] = 0.0
    else:
        dy_smooth = dy_list

    S = np.cumsum(dy_smooth)
    result: dict[str, Any] = {
        "frame_count": n,
        "S": [round(float(v), 3) for v in S],
        "total_travel_heights": round(float(S[-1]), 3),
    }

    if not band_hexes or len(band_hexes) < 2:
        return result

    band_rgbs = [parse_hex_rgb(hx) for hx in band_hexes]
    num_edges = len(band_rgbs) - 1

    # Select clean horizontal sampling strip (usually left text column where background is unobstructed)
    mw = max(4, int(round(w * margin_width)))
    if margin_side == "right":
        x0, x1 = w - mw, w
    elif margin_side == "both":
        x0, x1 = 0, w
    else:
        x0, x1 = 0, mw

    # For each edge k (transition from band k to band k+1), collect direct visible observations
    # and enforce sequential band ordering vertically top-to-bottom.
    obs_edges: list[list[tuple[int, float]]] = [[] for _ in range(num_edges)]

    for i, bgr in enumerate(frames):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
        strip = rgb[:, x0:x1, :]
        row_med = np.median(strip, axis=1)  # shape (h, 3)

        # Compute distance of every row to each unique band colour
        dists = np.stack([np.linalg.norm(row_med - c[None, :], axis=1) for c in band_rgbs], axis=1)
        nearest_idx = np.argmin(dists, axis=1)

        # Transition scan: for 2 or 3 bands where band 0 == band 2 (e.g. Red -> Butter -> Red),
        # compare band k vs band k+1 directly by looking at contiguous middle/outer segments.
        if len(band_rgbs) == 3 and np.linalg.norm(band_rgbs[0] - band_rgbs[2]) < 15.0:
            # 3-band A -> B -> A pattern (like Red -> Butter -> Red)
            d_a = np.linalg.norm(row_med - band_rgbs[0][None, :], axis=1)
            d_b = np.linalg.norm(row_med - band_rgbs[1][None, :], axis=1)
            is_b = d_b < d_a
            b_rows = np.where(is_b)[0]
            if len(b_rows) >= max(3, int(h * 0.03)):
                top_b = int(b_rows[0])
                bot_b = int(b_rows[-1])
                if top_b > 2 and top_b < h - 3:
                    obs_edges[0].append((i, top_b / float(h)))
                if bot_b > 2 and bot_b < h - 3:
                    obs_edges[1].append((i, (bot_b + 1) / float(h)))
        else:
            # General monotonic distinct-band transitions k -> k+1
            for k in range(num_edges):
                trans = np.where((nearest_idx[:-1] == k) & (nearest_idx[1:] == k + 1))[0]
                if len(trans):
                    y_pos = float(np.median(trans) + 0.5) / float(h)
                    if 0.02 < y_pos < 0.98:
                        obs_edges[k].append((i, y_pos))

    # Reconstruct continuous E1, E2 arrays using rigid world-anchor + direct observations
    for k in range(num_edges):
        key = f"E{k + 1}"
        obs = obs_edges[k]
        if not obs:
            result[key] = []
            result[f"{key}_note"] = "Edge not detected inside frame; check --band-colors or --margin-side."
            continue

        # Refine S scale if edge travel velocity is cleaner than optical flow
        obs_dict = {fi: yv for fi, yv in obs}
        world_offsets = [yv + float(S[fi]) for fi, yv in obs]
        anchor_world = float(np.median(world_offsets))

        edge_arr = []
        for fi in range(n):
            if fi in obs_dict:
                edge_arr.append(round(float(obs_dict[fi]), 3))
            else:
                edge_arr.append(round(anchor_world - float(S[fi]), 3))

        result[key] = edge_arr
        result[f"{key}_observed_frames"] = [obs[0][0], obs[-1][0]]

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calibrate MP4 clips for cinematic-web-craft (skip, warp, colors, bands)."
    )
    parser.add_argument("video", type=Path, help="Path to input MP4/MOV video clip")
    parser.add_argument(
        "--mode",
        choices=["skip", "warp", "colors", "bands", "all"],
        default="all",
        help="Calibration mode to run (default: all)",
    )
    parser.add_argument("--width", type=int, default=320, help="Analysis downscale width (default: 320)")
    parser.add_argument("--points", type=int, default=17, help="Number of points in warp LUT (default: 17)")
    parser.add_argument("--dup-threshold", type=float, default=None, help="Manual MAD threshold for duplicate frames")
    parser.add_argument("--tint-threshold", type=float, default=2.2, help="RGB norm threshold for frame-0 tint jump")
    parser.add_argument(
        "--band-colors",
        type=str,
        default="",
        help="Comma-separated band hex colours for --mode bands (e.g. '#9B1013,#FDE9AE,#9B1013')",
    )
    parser.add_argument(
        "--margin-side",
        choices=["left", "right", "both"],
        default="left",
        help="Clean background strip side for band detection (default: left)",
    )
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output file path")
    args = parser.parse_args()

    if not args.video.exists():
        sys.stderr.write(f"ERROR: Video not found: {args.video}\n")
        sys.exit(1)

    frames, meta = load_frames_small(args.video, target_width=args.width)
    report: dict[str, Any] = {"meta": meta}

    band_list = [c.strip() for c in args.band_colors.split(",") if c.strip()]

    if args.mode in ("skip", "all"):
        report["skip_analysis"] = analyze_skip(
            frames, dup_threshold=args.dup_threshold, tint_threshold=args.tint_threshold
        )
    if args.mode in ("warp", "all"):
        report["warp_analysis"] = analyze_warp(frames, points=args.points)
    if args.mode in ("colors", "all"):
        report["color_analysis"] = analyze_colors(frames)
    if args.mode == "bands" or (args.mode == "all" and band_list):
        report["bands_analysis"] = analyze_bands(
            frames, band_hexes=band_list if band_list else None, margin_side=args.margin_side
        )

    output_json = json.dumps(report, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output_json + "\n", encoding="utf-8")
        print(f"Wrote calibration report -> {args.out}")
    else:
        print(output_json)


if __name__ == "__main__":
    main()
