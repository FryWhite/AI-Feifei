from pathlib import Path

import pytest

from aipet.animation import AnimationState, discover_frames


def test_discovers_frames_in_numeric_order(tmp_path):
    folder = tmp_path / "talk"
    folder.mkdir()
    for index in (2, 0, 1):
        (folder / f"talk_{index}.png").touch()
    assert discover_frames("talk", tmp_path) == [
        folder / "talk_0.png",
        folder / "talk_1.png",
        folder / "talk_2.png",
    ]


def test_rejects_a_gap_in_frame_numbers(tmp_path):
    folder = tmp_path / "idle"
    folder.mkdir()
    (folder / "idle_0.png").touch()
    (folder / "idle_2.png").touch()
    with pytest.raises(ValueError, match="continuous"):
        discover_frames("idle", tmp_path)


def test_looping_animation_wraps():
    state = AnimationState(frame_count=2, frame_duration_ms=100, loop=True)
    assert state.advance(100) is False
    assert state.frame_index == 1
    assert state.advance(100) is False
    assert state.frame_index == 0


def test_one_shot_animation_finishes_on_last_frame():
    state = AnimationState(frame_count=3, frame_duration_ms=100, loop=False)
    assert state.advance(300) is True
    assert state.frame_index == 2

