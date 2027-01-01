"""Chọn phong cách edit ở bộ Content: cổng G1, kiểm lời, gói xuất, bàn giao. Dùng bản chụp danh mục, không cần bộ Edit."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ice import fixtures, ice

ROOT = Path(__file__).resolve().parents[1]


class EditStyle(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root = Path(self.tmp.name)
        env = mock.patch.dict(os.environ, {'ICE_EDIT_STYLES': 'ban-chup'}); env.start(); self.addCleanup(env.stop)
        self.p = ice.proj(self.root, 'E01'); self.st = ice.new(self.root, 'E01', 'neutral'); self.st['style_required'] = True

    def through(self, fmt='F02', cast='dialogue', stages=3):
        data = fixtures(fmt, cast)
        for i in range(stages):
            k = ice.STAGES[i]; ice.submit(self.p, self.st, k, data[i]); ice.approve(self.p, self.st, k, ['T01', 'H01', 'FINAL'][i], 'Synthetic test')
        return data

    def test_g1_needs_a_style(self):
        with self.assertRaisesRegex(ValueError, 'edit:styles'): self.through(stages=1)
        ice.set_style(self.p, self.st, 'chua-chon', 'Để sau'); ice.approve(self.p, self.st, 'topic', 'T01', 'ok'); self.assertIn('topic', self.st['approvals'])

    def test_old_project_is_not_blocked(self):
        self.st.pop('style_required'); self.through(); out = Path(ice.export(self.p, self.st)['export'])
        self.assertNotIn('edit_style', ice.load(out / 'video-edit-brief.json')); self.assertTrue(self.suite('cu', 'remotion-social')); self.assertIn('style:find', ice.handoff(self.p, self.st, 'cu', self.root / 'edit')['edit_style'])

    def test_unknown_style_and_ratio(self):
        with self.assertRaisesRegex(ValueError, 'chưa có phong cách'): ice.set_style(self.p, self.st, 'mau-nuoc', 'x')
        with self.assertRaisesRegex(ValueError, 'chỉ có khung'): ice.set_style(self.p, self.st, 'editorial-mascot-paper', 'x', '16:9')
        with self.assertRaises(ValueError): ice.set_style(self.p, self.st, 'cartoon-edutainment', ' ')

    def suite(self, name, track):
        d = self.root / 'edit' / 'projects' / name; (d / '00-intake' / 'script').mkdir(parents=True); ice.save(d / 'pipeline.state.json', {'track': track}); return d

    def test_export_and_handoff_follow_style(self):
        ice.set_style(self.p, self.st, 'cartoon-edutainment', 'Anh chọn', '16:9'); self.through()
        brief = ice.load(Path(ice.export(self.p, self.st)['export']) / 'video-edit-brief.json')
        self.assertEqual((brief['edit_style']['style'], brief['edit_style']['track'], brief['edit_style']['ratio']), ('cartoon-edutainment', 'cartoon-edutainment', '16:9'))
        (self.root / 'edit' / 'projects').mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, '--track cartoon-edutainment --style cartoon-edutainment'): ice.handoff(self.p, self.st, 'moi', self.root / 'edit')
        bad = self.suite('lech', 'trading-chart')
        with self.assertRaisesRegex(ValueError, 'đang ở hướng trading-chart'): ice.handoff(self.p, self.st, 'lech', self.root / 'edit')
        self.assertEqual(list((bad / '00-intake' / 'script').iterdir()), [])
        self.suite('dung', 'cartoon-edutainment'); self.assertEqual(ice.handoff(self.p, self.st, 'dung', self.root / 'edit')['edit_style'], 'Hoạt hình hai nhân vật đối thoại')

    def test_change_after_script_approval_needs_reopen(self):
        ice.set_style(self.p, self.st, 'cartoon-edutainment', 'x'); self.through()
        with self.assertRaisesRegex(ValueError, 'reopen'): ice.set_style(self.p, self.st, 'trading-chart', 'đổi')
        ice.reopen(self.p, self.st, 'script', 'đổi phong cách'); ice.set_style(self.p, self.st, 'trading-chart', 'đổi'); self.assertEqual(self.st['edit_style']['id'], 'trading-chart')

    def test_fit_hints_never_change_words(self):
        ice.set_style(self.p, self.st, 'cartoon-edutainment', 'x'); _, d, s = fixtures('F01', 'solo'); before = json.dumps(s)
        for x in s['segments']: x['on_screen'] = 'một hai ba bốn năm sáu bảy tám chín mười mười một'
        kinds = {f['edit_fit'] for f in ice.lint(s, self.st['edit_style'])['flags'] if 'edit_fit' in f}; self.assertTrue({'vai', 'chữ lớn', 'độ dài đoạn'} <= kinds, kinds)
        self.assertTrue(all(f['fix'] for f in ice.style_fit(s, self.st['edit_style']))); self.assertEqual(json.loads(before)['segments'][0]['text'], s['segments'][0]['text'])
        long = dict(s, segments=[dict(s['segments'][0], seconds=15, visual='Hộp giấy mở; đồng xu rơi')]); self.assertNotIn('độ dài đoạn', {f['edit_fit'] for f in ice.style_fit(long, self.st['edit_style'])})
        self.assertTrue(ice.style_fit_angle(self.st, d['angles'])); self.assertFalse(any('edit_fit' in f for f in ice.lint(s)['flags']))

    def test_edit_room_lessons_list_skill_and_duplicates(self):
        rows = [{'id': '1', 'skill': ['a', 'b'], 'text': 'Giọng đọc quá nhanh ở mở đầu', 'hits': 1}, {'id': '2', 'skill': 'c', 'text': 'Giọng đọc quá nhanh ở phần mở đầu', 'hits': 2}, {'id': '3', 'skill': ['cartoon-edutainment'], 'text': 'Soi cận mặt từng dáng', 'hits': 1}]
        ice.save(self.root / 'studio-library' / 'learned' / 'lessons.json', {'lessons': rows})
        out = ice.edit_room_lessons(self.root, skill='11-viral-blueprints/cartoon-edutainment')
        self.assertEqual([x['id'] for x in out], ['3', '1']); self.assertEqual(out[1]['hits'], 2); self.assertEqual(len(ice.edit_room_lessons(self.root)), 1)

    def test_cli(self):
        def run(*a): return subprocess.run([sys.executable, str(ROOT / 'engine' / 'ice.py'), '--root', str(self.root / 'ws'), *a], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONUTF8': '1'})
        self.assertTrue(json.loads(run('new', 'E02').stdout)['style_required'])
        r = run('edit-style', 'E02', '--style', 'trading-chart', '--note', 'Anh chọn'); self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual(json.loads(r.stdout)['track'], 'trading-chart')
        self.assertEqual(json.loads(run('learn-context', '--id', 'E02', '--stage', 'topic').stdout)['stage'], 'topic')


class NodeSuite(unittest.TestCase):
    def test_node(self):
        r = subprocess.run(['node', '--test', 'scripts/tests/edit-styles-clean.test.mjs'], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == '__main__': unittest.main()
