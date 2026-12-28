"""Tập mẫu công khai phải đi hết ba cổng, và dữ liệu tập chép sang máy khác vẫn dùng được."""
import shutil, tempfile, unittest
from pathlib import Path
from test_ice import ice

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = [d for d in (ROOT / 'examples').iterdir() if d.is_dir()]


class ExampleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.base = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def run_through(self, sample, root):
        p = ice.proj(root, 'MAU'); st = ice.new(root, 'MAU', 'cung-va-cau')
        for stage, pick in zip(ice.STAGES, ['T01', 'H01', 'FINAL']):
            ice.submit(p, st, stage, ice.load(sample / f'{stage}.json')); ice.approve(p, st, stage, pick, 'Tập mẫu')
        return p, st

    def test_samples_pass_every_gate(self):
        self.assertTrue(SAMPLES)
        for s in SAMPLES:
            p, st = self.run_through(s, self.base / s.name)
            self.assertTrue((Path(ice.export(p, st)['export']) / 'voice-script.txt').exists())

    def test_samples_have_no_lint_hints(self):
        for s in SAMPLES:
            self.assertEqual(ice.lint(ice.load(s / 'script.json'))['flags'], [])

    def test_workspace_moves_to_another_machine(self):
        old = self.base / 'may cu' / 'ice-workspace'; p, st = self.run_through(SAMPLES[0], old)
        ice.export(p, st); ice.golden(p, st, 'mẫu')
        new = self.base / 'Máy mới' / 'ice-workspace'; shutil.copytree(old, new); shutil.rmtree(old)
        q = ice.proj(new, 'MAU'); st = ice.state(q)
        for k in ice.STAGES: ice.active(q, st, k, True)
        ctx = ice.learning_context(new, 'cung-va-cau', 'script', None, 'VB01')
        self.assertTrue(ctx['approved_examples'])
        intake = self.base / 'edit' / 'projects' / 'phim' / '00-intake' / 'script'; intake.mkdir(parents=True)
        self.assertTrue(ice.handoff(q, st, 'phim', self.base / 'edit')['files'])


if __name__ == '__main__':
    unittest.main()
