#!/usr/bin/env python3
"""
prep_assets.py — Media inspection, web-ready transcoding, WebP poster/cutout export,
and base64 WOFF2 font inlining helper for cinematic-web-craft.

Subcommands:
  inspect      <media>                         Inspect codec, fps, audio, pixel format, faststart atom order
  optimize-mp4 <in.mp4> <out.mp4>              Transcode to silent H.264 yuv420p +faststart for WebCodecs
  poster-webp  <in.mp4|img> <out.webp>         Extract frame-0 poster or resize image to WebP (+ optional data URI)
  inline-font  <font.woff2> --family "Name"    Generate base64 @font-face CSS block for standalone HTML

Dependencies:
  - ffmpeg & ffprobe on PATH (for inspect / optimize-mp4 / MP4 poster extraction)
  - Pillow (`pip install Pillow`) for image resizing & WebP encoding
"""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def check_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        sys.stderr.write(f"ERROR: Required executable '{name}' not found on PATH.\n")
        sys.exit(2)
    return path


def check_mp4_faststart(path: Path) -> bool | None:
    """Scan top-level MP4 boxes to confirm `moov` appears before `mdat` (+faststart)."""
    try:
        with path.open("rb") as fh:
            size = path.stat().st_size
            pos = 0
            moov_pos = None
            mdat_pos = None
            while pos + 8 <= size:
                fh.seek(pos)
                header = fh.read(8)
                if len(header) < 8:
                    break
                box_size, box_type = struct.unpack(">I4s", header)
                if box_size == 1:
                    ext = fh.read(8)
                    if len(ext) < 8:
                        break
                    box_size = struct.unpack(">Q", ext)[0]
                elif box_size == 0:
                    box_size = size - pos
                if box_size < 8:
                    break
                if box_type == b"moov" and moov_pos is None:
                    moov_pos = pos
                elif box_type == b"mdat" and mdat_pos is None:
                    mdat_pos = pos
                pos += box_size
            if moov_pos is not None and mdat_pos is not None:
                return moov_pos < mdat_pos
            return None
    except OSError:
        return None


def cmd_inspect(args: argparse.Namespace) -> None:
    ffprobe = check_bin("ffprobe")
    target = args.file
    if not target.exists():
        sys.stderr.write(f"ERROR: File not found: {target}\n")
        sys.exit(1)

    proc = subprocess.run(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(target)],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    vstreams = [s for s in streams if s.get("codec_type") == "video"]
    astreams = [s for s in streams if s.get("codec_type") == "audio"]

    report: dict[str, Any] = {
        "file": str(target.name),
        "size_mb": round(target.stat().st_size / (1024 * 1024), 3),
        "has_audio": len(astreams) > 0,
        "faststart_moov_first": check_mp4_faststart(target) if target.suffix.lower() in (".mp4", ".m4v", ".mov") else None,
        "warnings": [],
    }

    if vstreams:
        v = vstreams[0]
        w = int(v.get("width", 0))
        h = int(v.get("height", 0))
        fps_raw = v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1"
        num, den = (int(p) for p in fps_raw.split("/")) if "/" in fps_raw else (float(fps_raw), 1)
        fps = round(num / den, 3) if den else 0.0
        pix_fmt = v.get("pix_fmt", "")
        codec = v.get("codec_name", "")
        report.update({
            "codec": codec,
            "profile": v.get("profile"),
            "pix_fmt": pix_fmt,
            "width": w,
            "height": h,
            "aspect": round(w / h, 4) if h else 0,
            "fps": fps,
            "nb_frames": int(v["nb_frames"]) if str(v.get("nb_frames", "")).isdigit() else None,
            "duration_s": round(float(v.get("duration") or data.get("format", {}).get("duration") or 0), 3),
        })
        if codec not in ("h264", "hevc", "av1", "vp9"):
            report["warnings"].append(f"Codec '{codec}' may not decode via WebCodecs; transcode to h264.")
        if pix_fmt and pix_fmt != "yuv420p":
            report["warnings"].append(f"Pixel format '{pix_fmt}' can fail on Safari/mobile WebCodecs; prefer yuv420p.")
    if report["has_audio"]:
        report["warnings"].append("Audio stream detected; strip audio (-an) for hero/hover clips.")
    if report["faststart_moov_first"] is False:
        report["warnings"].append("moov atom is after mdat; remux with -movflags +faststart.")

    print(json.dumps(report, indent=2))


def cmd_optimize_mp4(args: argparse.Namespace) -> None:
    ffmpeg = check_bin("ffmpeg")
    if not args.input.exists():
        sys.stderr.write(f"ERROR: Input not found: {args.input}\n")
        sys.exit(1)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    vf_parts = []
    if args.height:
        vf_parts.append(f"scale=-2:{args.height}")
    if args.fps:
        vf_parts.append(f"fps={args.fps}")

    cmd = [
        ffmpeg, "-y", "-i", str(args.input),
        "-an",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-profile:v", "high",
        "-crf", str(args.crf),
        "-preset", "slow",
        "-movflags", "+faststart",
    ]
    if vf_parts:
        cmd.extend(["-vf", ",".join(vf_parts)])
    cmd.append(str(args.output))

    subprocess.run(cmd, check=True)
    size_mb = args.output.stat().st_size / (1024 * 1024)
    print(f"Optimized -> {args.output} ({size_mb:.2f} MB, silent H.264 yuv420p +faststart)")


def cmd_poster_webp(args: argparse.Namespace) -> None:
    try:
        from PIL import Image
    except ImportError as exc:
        sys.stderr.write(f"ERROR: Pillow required (`pip install Pillow`). Details: {exc}\n")
        sys.exit(2)

    if not args.input.exists():
        sys.stderr.write(f"ERROR: Input not found: {args.input}\n")
        sys.exit(1)

    is_video = args.input.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv", ".m4v")
    tmp_path: Path | None = None
    try:
        if is_video:
            ffmpeg = check_bin("ffmpeg")
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                tmp_path = Path(tf.name)
            vf = f"select=eq(n\\,{args.frame})"
            subprocess.run(
                [ffmpeg, "-y", "-i", str(args.input), "-vf", vf, "-vframes", "1", str(tmp_path)],
                check=True,
                capture_output=True,
            )
            img = Image.open(tmp_path)
        else:
            img = Image.open(args.input)

        if args.width and img.width != args.width:
            ratio = args.width / float(img.width)
            new_h = max(1, int(round(img.height * ratio)))
            img = img.resize((args.width, new_h), Image.Resampling.LANCZOS)

        args.output.parent.mkdir(parents=True, exist_ok=True)
        img.save(args.output, format="WEBP", quality=args.quality, method=6)
        size_kb = args.output.stat().st_size / 1024.0
        print(f"Saved WebP -> {args.output} ({img.width}x{img.height}, {size_kb:.1f} KB)")

        if args.data_uri:
            b64 = base64.b64encode(args.output.read_bytes()).decode("ascii")
            print(f"data:image/webp;base64,{b64}")
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def cmd_inline_font(args: argparse.Namespace) -> None:
    if not args.font.exists():
        sys.stderr.write(f"ERROR: Font file not found: {args.font}\n")
        sys.exit(1)

    b64 = base64.b64encode(args.font.read_bytes()).decode("ascii")
    stretch_line = f"  font-stretch: {args.stretch};\n" if args.stretch else ""
    css = (
        "@font-face {\n"
        f"  font-family: '{args.family}';\n"
        f"  font-style: {args.style};\n"
        f"  font-weight: {args.weight};\n"
        f"{stretch_line}"
        "  font-display: swap;\n"
        f"  src: url(data:font/woff2;base64,{b64}) format('woff2');\n"
        "}\n"
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(css, encoding="utf-8")
        print(f"Wrote @font-face CSS -> {args.out} ({len(css) / 1024:.1f} KB)")
    else:
        print(css)


def main() -> None:
    parser = argparse.ArgumentParser(description="Asset inspection and preparation CLI for cinematic-web-craft.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ins = sub.add_parser("inspect", help="Audit video codec, fps, audio, pix_fmt, and faststart atom order")
    p_ins.add_argument("file", type=Path)
    p_ins.set_defaults(func=cmd_inspect)

    p_opt = sub.add_parser("optimize-mp4", help="Transcode silent WebCodecs-ready H.264 +faststart MP4")
    p_opt.add_argument("input", type=Path)
    p_opt.add_argument("output", type=Path)
    p_opt.add_argument("--height", type=int, default=None, help="Optional target height (e.g. 1080 or 720)")
    p_opt.add_argument("--fps", type=int, default=None, help="Optional output FPS (e.g. 24 or 25)")
    p_opt.add_argument("--crf", type=int, default=20, help="x264 CRF quality (default: 20)")
    p_opt.set_defaults(func=cmd_optimize_mp4)

    p_pos = sub.add_parser("poster-webp", help="Export frame-0 WebP poster or resized WebP thumbnail")
    p_pos.add_argument("input", type=Path)
    p_pos.add_argument("output", type=Path)
    p_pos.add_argument("--width", type=int, default=None, help="Optional resize width")
    p_pos.add_argument("--quality", type=int, default=86, help="WebP quality (default: 86)")
    p_pos.add_argument("--frame", type=int, default=0, help="Video frame index to extract (default: 0)")
    p_pos.add_argument("--data-uri", action="store_true", help="Print base64 data URI to stdout")
    p_pos.set_defaults(func=cmd_poster_webp)

    p_fnt = sub.add_parser("inline-font", help="Embed local .woff2 into a standalone @font-face CSS block")
    p_fnt.add_argument("font", type=Path)
    p_fnt.add_argument("--family", required=True, help="CSS font-family name")
    p_fnt.add_argument("--weight", default="400", help="Font weight or variable range (e.g. '100 900')")
    p_fnt.add_argument("--style", default="normal", help="Font style (normal / italic)")
    p_fnt.add_argument("--stretch", default="", help="Optional variable width range (e.g. '62% 125%')")
    p_fnt.add_argument("--out", type=Path, default=None, help="Optional output CSS file")
    p_fnt.set_defaults(func=cmd_inline_font)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
