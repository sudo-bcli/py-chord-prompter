"""Tests for CLI argument parsing / CLI 参数解析测试。"""
import unittest
from unittest import mock

from lib.cli import parse_arguments


class ParseArgumentsTests(unittest.TestCase):
    """Tests for the parser entrypoint / 解析入口测试。"""
    def test_parse_arguments_uses_default_config_path(self):
        with mock.patch("sys.argv", ["player.py"]):
            args, parser = parse_arguments()

        self.assertEqual(args.config_file, "songs/于是.json")
        self.assertIsNone(args.transpose)
        self.assertIsNone(args.tempo)
        self.assertIsNone(args.instrument)
        self.assertIsNotNone(parser)

    def test_parse_arguments_parses_all_overrides(self):
        with mock.patch("sys.argv", ["player.py", "songs/demo.json", "-t", "2", "-b", "90", "-i", "flute"]):
            args, parser = parse_arguments()

        self.assertEqual(args.config_file, "songs/demo.json")
        self.assertEqual(args.transpose, 2)
        self.assertEqual(args.tempo, 90)
        self.assertEqual(args.instrument, "flute")
        self.assertIsNotNone(parser)

if __name__ == "__main__":
    unittest.main()
