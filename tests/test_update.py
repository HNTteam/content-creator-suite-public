"""npm run update: kéo bản mới mà không mất luật tự học, dự án, bản riêng hay file người dùng tự sửa."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from test_portable import KEEP_OUT, ROOT, is_link

SHIPPED = '04-spoken-and-production-script/ice-production-script/SKILL.md'
COMMUNITY = '01-research-and-strategy/social-niche-research/SKILL.md'
OWN = '- **[VB01 · script]** Luật riêng của máy này _(key luat-rieng; bằng chứng E009:1)_'
END = '<!-- lessons:end -->'


@unittest.skipUnless(shutil.which('node') and shutil.which('git'), 'cần Node và Git')
class UpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmpl = tempfile.TemporaryDirectory(); src = Path(cls.tmpl.name) / 'src'
        shutil.copytree(ROOT, src, ignore=KEEP_OUT)
        cls.git(src, 'init', '-q', '-b', 'main'); cls.git(src, 'add', '-A'); cls.git(src, 'commit', '-qm', 'mot')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmpl.name, onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p))); cls.tmpl._finalizer.detach()

    @staticmethod
    def git(cwd, *a):
        r = subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@users.noreply.github.com', '-c', 'core.longpaths=true', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8')
        if r.returncode: raise AssertionError(r.stdout + r.stderr)
        return r.stdout.strip()

    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.base = Path(self.tmp).resolve() / 'Máy của bạn'; self.base.mkdir()
        self.up = self.base / 'up.git'; self.git(self.base, 'clone', '-q', '--bare', Path(self.tmpl.name) / 'src', self.up)
        self.suite = self.base / 'Bộ Content'; self.git(self.base, 'clone', '-q', self.up, self.suite)

    def tearDown(self):
        for link in self.base.glob('**/.claude/skills/*'):
            if is_link(link): os.rmdir(link) if os.name == 'nt' else os.unlink(link)
        shutil.rmtree(self.tmp, onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))

    def release(self, files):
        w = self.base / 'w'; self.git(self.base, 'clone', '-q', self.up, w)
        for rel, change in files.items():
            f = w / rel; f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(change(f.read_bytes().decode('utf-8') if f.exists() else '').encode('utf-8'))
        self.git(w, 'add', '-A'); self.git(w, 'commit', '-qm', 'ban moi'); self.git(w, 'push', '-q', 'origin', 'main')

    def update(self, script='scripts/update.mjs'):
        env = {k: v for k, v in os.environ.items() if k not in ('VIDEO_SKILLS_SUITE', 'SUITE_UPDATE_RUNNING')}
        return subprocess.run(['node', script, '--offline'], cwd=self.suite, env={**env, 'PYTHONUTF8': '1'}, capture_output=True, text=True, encoding='utf-8')

    def text(self, rel): return (self.suite / rel).read_text(encoding='utf-8')
    def edit(self, rel, fn): f = self.suite / rel; f.write_bytes(fn(f.read_bytes().decode('utf-8')).encode('utf-8'))
    def head(self): return self.git(self.suite, 'rev-parse', 'HEAD')

    def test_keeps_everything_that_belongs_to_this_machine(self):
        self.edit(COMMUNITY, lambda t: t + '\nban tu keo\n')
        (self.suite / '.sync-state.json').write_text(json.dumps({'files': {COMMUNITY: hashlib.sha1((self.suite / COMMUNITY).read_bytes()).hexdigest()}}), encoding='utf-8')
        self.edit('upstream.lock.json', lambda t: t + '\n')
        self.edit(SHIPPED, lambda t: t.replace(END, OWN + '\n' + END))
        self.edit('README.md', lambda t: t + '\nghi chu cua toi\n')
        (self.suite / 'docs' / 'moi.md').write_text('file cua toi', encoding='utf-8')
        for rel in ('private/dna.md', 'ice-workspace/projects/E009/ghi-chu.txt'):
            (self.suite / rel).parent.mkdir(parents=True, exist_ok=True); (self.suite / rel).write_text('rieng', encoding='utf-8')
        self.release({COMMUNITY: lambda t: t + '\nban moi\n', SHIPPED: lambda t: t + '\nphan moi\n', 'README.md': lambda t: t + '\nreadme moi\n', 'docs/moi.md': lambda t: 'cua kho'})
        r = self.update(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('XONG', r.stdout)
        self.assertEqual(self.head(), self.git(self.up, 'rev-parse', 'main'))
        self.assertIn('ban moi', self.text(COMMUNITY)); self.assertNotIn('ban tu keo', self.text(COMMUNITY))
        t = self.text(SHIPPED); self.assertIn('phan moi', t); self.assertEqual(t.count('luat-rieng'), 1); self.assertEqual(t.count('_(key '), 5)
        self.assertEqual(self.text('private/dna.md'), 'rieng'); self.assertEqual(self.text('ice-workspace/projects/E009/ghi-chu.txt'), 'rieng')
        (saved,) = (self.suite / '_cap-nhat-sao-luu').iterdir()
        self.assertEqual({f.relative_to(saved).as_posix() for f in saved.rglob('*') if f.is_file()}, {'README.md', 'docs/moi.md'})
        self.assertIn('ghi chu cua toi', (saved / 'README.md').read_text(encoding='utf-8')); self.assertEqual(self.text('docs/moi.md'), 'cua kho')
        self.assertEqual(self.git(self.suite, 'status', '--porcelain'), f'M {SHIPPED}')
        r = self.update('scripts/setup.mjs'); self.assertIn('Đã là bản mới nhất', r.stdout); self.assertTrue(r.stdout.strip().endswith('KẾT QUẢ: CẬP NHẬT OK'), r.stdout)

    def test_stops_without_changes(self):
        self.edit('README.md', lambda t: t + 'sua')
        self.release({'README.md': lambda t: t + 'moi'}); before = self.head()
        self.git(self.suite, 'remote', 'set-url', 'origin', 'https://github.com/HNTteam/content-creator-suite.git')
        r = self.update(); self.assertEqual(r.returncode, 0); self.assertIn('Máy chính', r.stdout)
        self.git(self.suite, 'remote', 'set-url', 'origin', str(self.up)); self.git(self.suite, 'commit', '-qam', 'rieng')
        mine = self.head(); r = self.update(); self.assertEqual(r.returncode, 1); self.assertIn('commit riêng', r.stdout); self.assertEqual(self.head(), mine); self.assertNotEqual(mine, before)
        other = self.base / 'khac'; other.mkdir(); self.git(other, 'init', '-q', '-b', 'main'); (other / 'a').write_text('a'); self.git(other, 'add', '-A'); self.git(other, 'commit', '-qm', 'x')
        self.git(self.suite, 'remote', 'set-url', 'origin', str(other)); r = self.update(); self.assertEqual(r.returncode, 1); self.assertIn('lịch sử khác', r.stdout); self.assertEqual(self.head(), mine)
        shutil.rmtree(self.suite / '.git', onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        r = self.update(); self.assertEqual(r.returncode, 1); self.assertIn('git clone', r.stdout); self.assertIn('sua', self.text('README.md'))


if __name__ == '__main__':
    unittest.main()
