"""Đăng bản công khai và đồng bộ skill: không lộ bản riêng, không kéo lại nội dung đã loại."""
import json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOREPLY = 'test@users.noreply.github.com'


def run(cwd, *args, email=NOREPLY):
    env = {**os.environ, 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}
    for who in ('AUTHOR', 'COMMITTER'):
        env[f'GIT_{who}_NAME'] = 'Test'; env[f'GIT_{who}_EMAIL'] = email
    return subprocess.run([str(a) for a in args], cwd=cwd, env=env, capture_output=True, text=True, encoding='utf-8')


def put(root, name, text):
    f = Path(root) / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding='utf-8')


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True); self.base = Path(self.tmp.name).resolve()
    def tearDown(self): self.tmp.cleanup()
    def git(self, cwd, *a):
        r = run(cwd, 'git', *a); self.assertEqual(r.returncode, 0, r.stderr); return r.stdout.strip()


@unittest.skipUnless(shutil.which('node') and shutil.which('git'), 'cần Node và Git')
class PublishTests(Base):
    def setUp(self):
        super().setUp(); self.repo = self.base / 'kho riêng'; self.bare = self.base / 'public.git'
        self.git(self.base, 'init', '-q', '--bare', '-b', 'main', self.bare)
        (self.repo / 'scripts').mkdir(parents=True); shutil.copy(ROOT / 'scripts/publish-public.mjs', self.repo / 'scripts')
        put(self.repo, 'scripts/run-tests.mjs', 'process.exit(0)\n'); put(self.repo, 'VERSION', '1.0.0\n'); put(self.repo, '.gitignore', '/private/\n')
        put(self.repo, 'sources.registry.json', json.dumps({'skillsUpstream': [{'targetGroup': '03-x', 'exclude': ['corpus'], 'syncRules': [{'destName': 'viet'}]}]}))
        put(self.repo, '01-a/s/SKILL.md', '<!-- lessons:start -->\n- luật mẫu\n<!-- lessons:end -->\n')
        self.git(self.repo, 'init', '-q', '-b', 'main'); put(self.repo, 'cu.txt', 'bí mật cũ'); self.commit('lịch sử riêng')
        (self.repo / 'cu.txt').unlink(); self.commit('bản sạch')
    def commit(self, msg): self.git(self.repo, 'add', '-A'); self.git(self.repo, 'commit', '-q', '-m', msg)
    def publish(self, *a, **k): return run(self.repo, 'node', 'scripts/publish-public.mjs', '--remote', self.bare, *a, **k)
    def refused(self, part, *a, **k):
        r = self.publish('--push', *a, **k); self.assertEqual(r.returncode, 1, r.stdout); self.assertIn(part, r.stderr); self.assertEqual(self.git(self.bare, 'for-each-ref'), '')
        return r

    def test_dry_run_pushes_nothing_and_shows_lessons(self):
        r = self.publish(); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn('- luật mẫu', r.stdout); self.assertIn('CHẠY THỬ', r.stdout); self.assertEqual(self.git(self.bare, 'for-each-ref'), '')
    def test_push_twice_without_private_history(self):
        self.assertEqual(self.publish('--push').returncode, 0); self.assertEqual(self.git(self.bare, 'rev-list', '--count', 'main'), '1')
        first = self.git(self.bare, 'rev-parse', 'main'); self.assertIn('không cần đẩy', self.publish('--push').stdout)
        put(self.repo, 'moi.txt', 'mới'); self.commit('ghi chú nội bộ'); r = self.publish('--push'); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn('moi.txt', r.stdout)
        self.assertEqual(self.git(self.bare, 'rev-parse', 'main^'), first); self.assertNotIn('nội bộ', self.git(self.bare, 'log', '--format=%s', 'main'))
        self.assertNotIn('cu.txt', self.git(self.bare, 'log', '--name-only', '--format=', 'main'))
    def test_refuses_dirty_tree(self): put(self.repo, 'x.txt', 'x'); self.refused('chưa commit')
    def test_refuses_banned_files(self):
        for name in ['ice-workspace/a.json', '_backup/a.md', '03-x/viet/corpus/bai.md', 'a.mp4', '.env', 'khoa.pem']: put(self.repo, name, 'x')
        self.git(self.repo, 'add', '-f', '.'); put(self.repo, 'private/a.md', 'x'); self.git(self.repo, 'add', '-f', 'private/a.md'); self.git(self.repo, 'commit', '-q', '-m', 'x'); r = self.refused('private/a.md')
        for name in ['ice-workspace/a.json', '_backup/a.md', '03-x/viet/corpus/bai.md', 'a.mp4', '.env', 'khoa.pem']: self.assertIn(name, r.stderr)
    def test_refuses_secret_email_home_path_without_printing_them(self):
        secret = 'ghp_' + 'a1' * 18; mail = 'ai.do' + '@' + 'gmail.com'; home = 'C:' + '\\Users\\' + 'aido\\x'
        put(self.repo, 'a.md', f'{secret}\n'); put(self.repo, 'b.md', f'{mail}\n'); put(self.repo, 'c.md', f'{home}\n'); self.commit('x'); r = self.refused('a.md:1')
        self.assertIn('b.md:1', r.stderr); self.assertIn('c.md:1', r.stderr)
        for s in (secret, mail, home): self.assertNotIn(s, r.stderr + r.stdout)
    def test_refuses_tracked_copy_of_private_file(self):
        put(self.repo, 'dna.md', 'định hướng thật'); self.commit('x'); put(self.repo, 'private/dna.md', 'định hướng thật'); self.refused('trùng bản riêng')
    def test_refuses_failing_tests(self): put(self.repo, 'scripts/run-tests.mjs', 'process.exit(1)\n'); self.commit('x'); self.refused('test lỗi')
    def test_refuses_personal_git_identity(self): self.refused('email tác giả', email='ai' + '@' + 'example.com')
    def test_missing_public_repo(self):
        shutil.move(self.bare, self.base / 'x.git'); self.assertEqual(self.publish().returncode, 0); r = self.publish('--push'); self.assertEqual(r.returncode, 1); self.assertIn('không đọc được', r.stderr)


@unittest.skipUnless(shutil.which('node') and shutil.which('git'), 'cần Node và Git')
class SyncTests(Base):
    def sync(self, rule, exclude=()):
        up = self.base / 'up'
        if not up.exists():
            for name in ['SKILL.md', 'skills/a/SKILL.md']: put(up, name, '---\nname: goc\n---\n')
            for name in ['corpus/bai.md', 'research/x.py', 'skills/a/corpus/b.md', 'skills/a/ref.md']: put(up, name, 'x')
            if self.licensed: put(up, 'LICENSE', 'MIT gốc')
            self.git(self.base, 'init', '-q', '-b', 'main', up); self.git(up, 'add', '-A'); self.git(up, 'commit', '-q', '-m', 'x')
        suite = self.base / 'suite'; (suite / 'scripts/lib').mkdir(parents=True, exist_ok=True)
        for f in ['scripts/sync-upstream.mjs', 'scripts/lib/paths.mjs']: shutil.copy(ROOT / f, suite / f)
        put(suite, 'private/g/s/ref.md', 'riêng'); put(suite, 'sources.registry.json', json.dumps({'skillsUpstream': [{'id': 'u', 'repo': 'u', 'gitUrl': up.as_uri(), 'targetGroup': 'g', 'exclude': list(exclude), 'syncRules': [rule]}]}))
        r = run(suite, 'node', 'scripts/sync-upstream.mjs', 'sync', '--force'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('synced 1', r.stdout)
        self.assertEqual((suite / 'private/g/s/ref.md').read_text(encoding='utf-8'), 'riêng'); return suite / 'g/s'
    def test_excluded_folders_never_come_back(self):
        self.licensed = True; rule = {'sourceSubdir': '.', 'mode': 'root', 'destName': 's'}
        for _ in range(2):
            d = self.sync(rule, ['corpus', 'research']); self.assertFalse((d / 'corpus').exists()); self.assertFalse((d / 'research').exists()); self.assertTrue((d / 'skills/a/corpus/b.md').exists())
    def test_subfolder_skill_gets_upstream_license(self):
        self.licensed = True; d = self.sync({'sourceSubdir': 'skills/a', 'mode': 'single', 'destName': 's'}, ['corpus'])
        self.assertEqual((d / 'LICENSE').read_text(encoding='utf-8'), 'MIT gốc'); self.assertFalse((d / 'corpus').exists()); self.assertTrue((d / 'ref.md').exists())
    def test_own_license_note_survives_sync(self):
        self.licensed = False; rule = {'sourceSubdir': 'skills/a', 'mode': 'single', 'destName': 's'}; d = self.sync(rule); put(d, 'LICENSE-NOTICE.md', 'khai trong SKILL.md'); self.sync(rule)
        self.assertEqual((d / 'LICENSE-NOTICE.md').read_text(encoding='utf-8'), 'khai trong SKILL.md')
    def test_cooldown_check_leaves_lock_untouched(self):
        self.licensed = True; self.sync({'sourceSubdir': '.', 'mode': 'root', 'destName': 's'}); suite = self.base / 'suite'; lock = (suite / 'upstream.lock.json').read_bytes(); (suite / '.sync-state.json').unlink()
        for cmd in ('auto', 'check'): self.assertEqual(run(suite, 'node', 'scripts/sync-upstream.mjs', cmd).returncode, 0)
        self.assertEqual((suite / 'upstream.lock.json').read_bytes(), lock); self.assertNotIn(b'lastCheckedAt', lock); self.assertIn('cooldown', run(suite, 'node', 'scripts/sync-upstream.mjs', 'auto').stdout)
    def test_registry_excludes_copied_articles(self):
        reg = json.loads((ROOT / 'sources.registry.json').read_text(encoding='utf-8-sig')); item = next(x for x in reg['skillsUpstream'] if x['id'] == 'cuongducle-viet-humanize')
        self.assertEqual(item['exclude'], ['corpus', 'research'])
        for x in item['exclude']: self.assertFalse((ROOT / item['targetGroup'] / 'viet-humanize' / x).exists())


if __name__ == '__main__':
    unittest.main()
