import sys
from pathlib import Path

import pytest
from PIL import Image
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).parents[1]))
from plan import Plan, sample_plan, seconds
from render import FADE, SIZE, animatic, frame, pictures, sheet


def test_sample_follows_the_rules():
    plan = sample_plan()
    assert len(plan.scenes) == 5
    assert all(len(s.narration.split()) <= 18 and len(s.caption.split()) <= 6 for s in plan.scenes)


def test_longer_narration_gets_more_time():
    short, long = sample_plan().scenes[0].model_copy(update={"narration": "Hi"}), sample_plan().scenes[0]
    assert seconds(short) == 2.5 and seconds(long) > 2.5


def test_empty_plan_is_refused():
    with pytest.raises(ValidationError):
        Plan(title="x", style="y", colors=["#000000", "#ffffff"], scenes=[])


def test_own_pictures_are_used(tmp_path):
    Image.new("RGB", (400, 400), "#00ff00").save(tmp_path / "scene-2.png")
    files = pictures(tmp_path, 3)
    assert files == [None, tmp_path / "scene-2.png", None]
    assert frame(sample_plan(), 1, files[1]).getpixel((360, 500)) == (0, 255, 0)
    assert sheet(sample_plan(), tmp_path).width > SIZE[0]


def test_video_is_written(tmp_path):
    plan = sample_plan().model_copy(update={"scenes": sample_plan().scenes[:2]})
    assert animatic(plan, tmp_path / "out.mp4").stat().st_size > 5000
    assert FADE < 2.5
