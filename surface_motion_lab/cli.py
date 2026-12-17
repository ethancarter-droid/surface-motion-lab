from __future__ import annotations

import argparse
from pathlib import Path

from .video import create_contact_sheet, extract_frames, inspect_video, write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="surface-motion-lab",
        description="Extract review frames and metadata from a video.",
    )
    parser.add_argument("video", type=Path, help="Path to a video file")
    parser.add_argument("--interval", type=float, default=1.0,
                        help="Seconds between sampled frames (default: 1.0)")
    parser.add_argument("--max-frames", type=int, default=120,
                        help="Maximum number of frames to extract (default: 120)")
    parser.add_argument("--output", type=Path, default=Path("runs/session"),
                        help="Output directory (default: runs/session)")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if not args.video.is_file():
        raise SystemExit(f"Video file not found: {args.video}")

    frames_dir = args.output / "frames"
    metadata = inspect_video(args.video)
    frames = extract_frames(args.video, frames_dir, args.interval, args.max_frames)
    create_contact_sheet(frames_dir, frames, args.output / "contact_sheet.jpg")
    write_report(args.output / "video_report.json", metadata, frames)

    print(f"Video: {metadata['width']}x{metadata['height']} @ {metadata['fps']} fps")
    print(f"Duration: {metadata['duration_seconds']} seconds")
    print(f"Extracted: {len(frames)} frames")
    print(f"Results: {args.output.resolve()}")


if __name__ == "__main__":
    main()
