from pathlib import Path

import pytest

from surface_motion_lab.video import inspect_video


def test_inspect_video_rejects_missing_or_invalid_file(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        inspect_video(tmp_path / "missing.mp4")
