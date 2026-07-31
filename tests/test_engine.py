"""Tests for engine helper functions / 引擎辅助函数测试。"""
import sys
import types
import unittest
from unittest import mock

music21_module = types.ModuleType("music21")
pitch_module = types.ModuleType("music21.pitch")


class DummyPitch:
    def __init__(self, value):
        self.value = value
        self.midi = 0


pitch_module.Pitch = DummyPitch
music21_module.pitch = pitch_module
sys.modules.setdefault("music21", music21_module)
sys.modules.setdefault("music21.pitch", pitch_module)

from lib.engine import _build_lyric_groups, _render_group_prompt, _display_width, _pad_right_display, _center_display, run_count_in


class DummyCountInPart:
    def __init__(self):
        self.play_note_calls = []

    def play_note(self, midi_pitch, volume, length):
        self.play_note_calls.append((midi_pitch, volume, length))


class EngineHelperTests(unittest.TestCase):
    """Tests for display formatting and lyric grouping / 显示格式与歌词分组测试。"""
    def test_display_width_counts_cjk_as_two_columns(self):
        self.assertEqual(_display_width("爱"), 2)
        self.assertEqual(_display_width("A"), 1)

    def test_pad_and_center_helpers_format_text(self):
        self.assertEqual(_pad_right_display("hi", 4), "hi  ")
        self.assertEqual(_center_display("hi", 4), " hi ")

    def test_build_lyric_groups_groups_consecutive_steps(self):
        steps = [
            {"chord": "C", "lyric": "one", "group": 1},
            {"chord": "F", "lyric": "two", "group": 1},
            {"chord": "G", "lyric": "three"},
        ]

        groups = _build_lyric_groups(steps)

        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0]["key"], 1)
        self.assertEqual(groups[1]["key"], "__single_2")

    def test_render_group_prompt_returns_two_lines(self):
        group_steps = [{"chord": "C", "lyric": "hello"}, {"chord": "F", "lyric": "world"}]

        chord_line, lyric_line = _render_group_prompt(group_steps, active_step_index=1, enable_color=False)

        self.assertIn("[C]", chord_line)
        self.assertIn("[F]", chord_line)
        self.assertEqual(lyric_line, "hello  world")

    def test_run_count_in_plays_four_audio_cues_when_part_is_present(self):
        count_in_part = DummyCountInPart()

        with mock.patch("lib.engine.time.sleep"):
            run_count_in(count_in_part, "C6", 0)

        self.assertEqual(len(count_in_part.play_note_calls), 4)

    def test_run_count_in_executes_without_audio_dependencies(self):
        with mock.patch("lib.engine.time.sleep"):
            run_count_in()


if __name__ == "__main__":
    unittest.main()
