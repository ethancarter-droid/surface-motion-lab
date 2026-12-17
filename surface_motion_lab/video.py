from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import cv2
from PIL import Image, ImageDraw


def inspect_video(video_path: Path) -> dict[str, Any]:
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    capture.release()

    duration = frame_count / fps if fps > 0 else 0.0
    return {
        "file_name": video_path.name,
        "frames": frame_count,
        "fps": round(fps, 3),
        "width": width,
        "height": height,
        "duration_seconds": round(duration, 3),
    }


def extract_frames(
    video_path: Path,
    output_dir: Path,
    interval_seconds: float = 1.0,
    max_frames: int = 120,
) -> list[dict[str, Any]]:
    if interval_seconds <= 0:
        raise ValueError("interval_seconds must be greater than zero")
    if max_frames <= 0:
        raise ValueError("max_frames must be greater than zero")

    output_dir.mkdir(parents=True, exist_ok=True)
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
    if fps <= 0:
        capture.release()
        raise ValueError("Video does not report a usable frame rate")

    step = max(1, round(fps * interval_seconds))
    records: list[dict[str, Any]] = []
    frame_index = 0
    saved = 0

    while saved < max_frames:
        ok, frame = capture.read()
        if not ok:
            break

        if frame_index % step == 0:
            timestamp = frame_index / fps
            filename = f"frame_{saved:04d}_{timestamp:08.3f}s.jpg"
            destination = output_dir / filename
            if not cv2.imwrite(str(destination), frame):
                capture.release()
                raise OSError(f"Could not write frame: {destination}")
            records.append({
                "file": filename,
                "frame_index": frame_index,
                "timestamp_seconds": round(timestamp, 3),
            })
            saved += 1

        frame_index += 1

    capture.release()
    return records


def create_contact_sheet(
    frame_dir: Path,
    frame_records: list[dict[str, Any]],
    destination: Path,
    columns: int = 4,
    thumb_width: int = 320,
) -> None:
    if not frame_records:
        raise ValueError("No frames were extracted")
    if columns <= 0:
        raise ValueError("columns must be greater than zero")

    thumbs = []
    label_height = 28
    for record in frame_records:
        image = Image.open(frame_dir / record["file"]).convert("RGB")
        ratio = thumb_width / image.width
        image = image.resize((thumb_width, int(image.height * ratio)))
        tile = Image.new("RGB", (thumb_width, image.height + label_height), "white")
        tile.paste(image, (0, label_height))
        draw = ImageDraw.Draw(tile)
        draw.text((8, 7), f't = {record["timestamp_seconds"]:.2f}s', fill="black")
        thumbs.append(tile)

    rows = (len(thumbs) + columns - 1) // columns
    tile_w, tile_h = thumbs[0].size
    sheet = Image.new("RGB", (columns * tile_w, rows * tile_h), "#d9dce1")
    for index, thumb in enumerate(thumbs):
        x = (index % columns) * tile_w
        y = (index // columns) * tile_h
        sheet.paste(thumb, (x, y))

    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination, quality=90)


def write_report(destination: Path, metadata: dict[str, Any], frames: list[dict[str, Any]]) -> None:
    report = {
        "tool": "SurfaceMotion Lab",
        "version": "0.1.0",
        "video": metadata,
        "sampling": {
            "frames_extracted": len(frames),
            "frames": frames,
        },
        "limitations": [
            "Sampled frames may miss brief motion.",
            "This report does not infer text, keystrokes, identity, or intent.",
            "Human review of the original recording is required.",
        ],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
