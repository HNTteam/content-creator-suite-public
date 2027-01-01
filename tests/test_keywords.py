"""Chạy bài kiểm của topic:keywords và vo:preview (viết bằng Node, không gọi mạng)."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class KeywordsPreview(unittest.TestCase):
    def test_node_suite(self):
        r = subprocess.run(['node', '--test', 'scripts/tests/keywords-preview.test.mjs'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
