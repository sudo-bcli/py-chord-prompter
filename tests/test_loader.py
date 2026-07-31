"""Tests for config loader / 配置加载器测试。"""
import argparse
import json
import os
import tempfile
import unittest

from lib.loader import load_config


class LoadConfigTests(unittest.TestCase):
    """Tests for loading and validating song config / 歌曲配置加载与校验测试。"""
    def _write_temp_json(self, payload):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
            json.dump(payload, handle)
            temp_path = handle.name
        return temp_path

    def tearDown(self):
        for path in list(globals().get("_temp_paths", [])):
            if os.path.exists(path):
                os.remove(path)

    def test_load_config_accepts_valid_song(self):
        payload = {
            "metadata": {"title": "Test Song", "artist": "Tester", "language": "zh-CN"},
            "transpose_shift": 0,
            "tempo_bpm": 80,
            "count_in_note": "C6",
            "backing_progression": [{"chord": "C", "length": 4.0, "lyric": "hello", "group": 1}],
            "chord_library": {"C": ["C3", "E3", "G3", "C4"]},
        }
        path = self._write_temp_json(payload)
        self.addCleanup(lambda: os.remove(path) if os.path.exists(path) else None)

        config = load_config(path, argparse.ArgumentParser())

        self.assertEqual(config["metadata"]["title"], "Test Song")

    def test_load_config_rejects_missing_required_key(self):
        payload = {
            "metadata": {"title": "Test Song", "artist": "Tester", "language": "zh-CN"},
            "tempo_bpm": 80,
            "count_in_note": "C6",
            "backing_progression": [],
            "chord_library": {},
        }
        path = self._write_temp_json(payload)
        self.addCleanup(lambda: os.remove(path) if os.path.exists(path) else None)

        with self.assertRaises(SystemExit):
            load_config(path, argparse.ArgumentParser())

    def test_load_config_rejects_unknown_chord_reference(self):
        payload = {
            "metadata": {"title": "Test Song", "artist": "Tester", "language": "zh-CN"},
            "transpose_shift": 0,
            "tempo_bpm": 80,
            "count_in_note": "C6",
            "backing_progression": [{"chord": "Am", "length": 4.0, "lyric": "hello", "group": 1}],
            "chord_library": {"C": ["C3", "E3", "G3", "C4"]},
        }
        path = self._write_temp_json(payload)
        self.addCleanup(lambda: os.remove(path) if os.path.exists(path) else None)

        with self.assertRaises(SystemExit):
            load_config(path, argparse.ArgumentParser())


if __name__ == "__main__":
    unittest.main()
