# SurfaceMotion Lab

**A reproducible toolkit for inspecting hand and surface motion in video.**

SurfaceMotion Lab extracts representative frames, creates contact sheets, and records basic video metadata so researchers can review visible motion patterns. It is designed for transparent, human-reviewed experiments—not for recovering private text, passwords, or unseen keystrokes.

## Features

- Inspect video properties (duration, frame rate, resolution).
- Extract frames at a configurable interval.
- Generate a labelled contact sheet for quick review.
- Save a machine-readable `video_report.json`.
- Keep processing local by default.

## Quick start

### 1. Requirements

- Python 3.10+
- FFmpeg is optional; OpenCV handles common video formats.

### 2. Install

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Run

```bash
python -m surface_motion_lab.cli path/to/video.mp4 --interval 1.0 --output runs/demo
```

This creates:
- `runs/demo/frames/` — extracted JPEG frames
- `runs/demo/contact_sheet.jpg` — overview image
- `runs/demo/video_report.json` — video metadata and extraction details

## Example

```bash
python -m surface_motion_lab.cli sample.mp4 --interval 0.5 --max-frames 80
```

## Project structure

```text
surface-motion-lab/
├── surface_motion_lab/
│   ├── __init__.py
│   ├── cli.py
│   └── video.py
├── tests/
│   └── test_video.py
├── .gitignore
├── LICENSE
├── pyproject.toml
└── requirements.txt
```

## Research and privacy notes

- Use videos you recorded yourself or have permission to analyse.
- Avoid recording bystanders or sensitive information.
- The toolkit does not infer typed words or identify what someone entered.
- Frame sampling can miss brief events; inspect the original video before drawing conclusions.
- Do not treat visual estimates as proof of a person's actions or intent.

## Roadmap

- [ ] Optional motion-region visualisation
- [ ] Timestamped annotation export
- [ ] Reproducible experiment configuration
- [ ] Benchmark clips with consent and documented labels

## License

MIT. See [LICENSE](LICENSE).
