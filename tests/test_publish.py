"""Đăng bản công khai và đồng bộ skill: không lộ bản riêng, không kéo lại nội dung đã loại."""
import hashlib, json, os, re, shutil, subprocess, tempfile, unittest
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
    """Chạy bộ đồng bộ thật với kho giả trên máy. Chỉ đổi danh sách nguồn đã khóa, đường truyền và bước quét virus."""
    ROOT_RULE = {'sourceSubdir': '.', 'mode': 'root', 'destName': 's'}

    def upstream(self, text):
        for name in ('ref.md', 'corpus/bai.md', 'research/x.py', 'skills/a/ref.md', 'LICENSE'): put(self.up, name, text)
        put(self.up, 'SKILL.md', '---\nname: goc\ndescription: thử\n---\n')
        self.git(self.up, 'add', '-A'); self.git(self.up, 'commit', '-q', '-m', text)
        return self.git(self.up, 'rev-parse', 'HEAD')

    def prepare(self, rule, exclude=()):
        self.up = self.base / 'kho' / 'up.git'; self.up.mkdir(parents=True); self.git(self.up, 'init', '-q', '-b', 'main')
        old = self.upstream('cu'); url = 'https://github.com/test/up'
        self.suite = suite = self.base / 'suite'; (suite / 'scripts/lib').mkdir(parents=True)
        for f in ('sync-upstream.mjs', 'lib/paths.mjs', 'lib/secure-sync.mjs', 'lib/safe-github.mjs'): shutil.copy(ROOT / 'scripts' / f, suite / 'scripts' / f)
        items = [{'id': 'u', 'repo': url, 'gitUrl': url + '.git', 'branch': 'main', 'targetGroup': 'g', 'exclude': list(exclude), 'syncRules': [rule]}]
        locked = hashlib.sha256(json.dumps(items, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
        lib = suite / 'scripts/lib/safe-github.mjs'; code = lib.read_text(encoding='utf-8')
        for pat, new in ((r"(const lockedRules = ')[^']*'", rf"\g<1>{locked}'"),
                         (r'const gitArgs=\[', "const gitArgs=['-c'," + json.dumps(f'url.{(self.base / "kho").as_uri()}/.insteadOf=https://github.com/test/') + ','),
                         (r"GIT_ALLOW_PROTOCOL:'https'", "GIT_ALLOW_PROTOCOL:'https:file'"),
                         (r'export function scanFolder\(dir\) \{', 'export function scanFolder(dir) {return;')):
            code, n = re.subn(pat, lambda m, new=new: m.expand(new) if '\\g<' in new else new, code); self.assertEqual(n, 1, pat)
        lib.write_text(code, encoding='utf-8')
        put(suite, 'sources.registry.json', json.dumps({'skillsUpstream': items}, ensure_ascii=False))
        put(suite, 'upstream.lock.json', json.dumps({'skillsUpstream': {'u': {'repo': url, 'commit': old}}}))
        put(suite, 'g/s/ref.md', 'cu'); put(suite, 'g/s/LICENSE', 'giấy phép trên máy'); put(suite, 'private/g/s/ref.md', 'riêng')
        return suite / 'g/s'

    def cmd(self, *a, code=0):
        r = run(self.suite, 'node', 'scripts/sync-upstream.mjs', *a); self.assertEqual(r.returncode, code, r.stdout + r.stderr); return r.stdout

    def locked(self): return json.loads((self.suite / 'upstream.lock.json').read_text(encoding='utf-8'))['skillsUpstream']['u']['commit']

    def test_excluded_folders_never_come_back(self):
        d = self.prepare({**self.ROOT_RULE, 'sourceSubdir': 'skills/a'}, ['corpus', 'research'])
        tip = self.upstream('moi'); self.assertIn('UPDATED', self.cmd('sync'))
        self.assertEqual((d / 'ref.md').read_text(encoding='utf-8'), 'moi'); self.assertEqual(self.locked(), tip)
        self.assertEqual(sorted(p.name for p in d.iterdir()), ['LICENSE', 'ref.md'])
        self.assertEqual((self.suite / 'private/g/s/ref.md').read_text(encoding='utf-8'), 'riêng')

    def test_excluded_paths_do_not_block_an_update(self):
        d = self.prepare(self.ROOT_RULE, ['corpus', 'research', 'skills', 'LICENSE'])
        self.upstream('moi'); self.assertIn('UPDATED', self.cmd('sync')); self.assertEqual((d / 'ref.md').read_text(encoding='utf-8'), 'moi')
        self.assertFalse((d / 'corpus').exists()); self.assertFalse((d / 'research').exists())

    def test_local_edits_are_held(self):
        d = self.prepare({**self.ROOT_RULE, 'sourceSubdir': 'skills/a'}); old = self.locked(); put(self.suite, 'g/s/ref.md', 'sửa trên máy')
        self.upstream('moi'); self.assertIn('HOLD', self.cmd('sync', code=1))
        self.assertEqual((d / 'ref.md').read_text(encoding='utf-8'), 'sửa trên máy'); self.assertEqual(self.locked(), old)

    def test_license_change_needs_review(self):
        d = self.prepare(self.ROOT_RULE, ['corpus', 'research', 'skills']); old = self.locked()
        self.upstream('moi'); self.assertIn('HOLD', self.cmd('sync', code=1))
        self.assertEqual((d / 'LICENSE').read_text(encoding='utf-8'), 'giấy phép trên máy'); self.assertEqual((d / 'ref.md').read_text(encoding='utf-8'), 'cu'); self.assertEqual(self.locked(), old)

    def test_own_license_note_survives_sync(self):
        d = self.prepare({**self.ROOT_RULE, 'sourceSubdir': 'skills/a'}); put(d, 'LICENSE-NOTICE.md', 'khai trong SKILL.md')
        self.upstream('moi'); self.assertIn('UPDATED', self.cmd('sync'))
        self.assertEqual((d / 'LICENSE-NOTICE.md').read_text(encoding='utf-8'), 'khai trong SKILL.md')

    def test_every_github_skill_ships_a_license(self):
        reg = json.loads((ROOT / 'sources.registry.json').read_text(encoding='utf-8-sig')); seen = 0
        for item in reg['skillsUpstream']:
            for rule in item['syncRules']:
                if not rule.get('destName'): continue
                seen += 1; d = ROOT / item['targetGroup'] / rule['destName']
                self.assertTrue(any(d.glob('LICENSE*')), d)
        self.assertGreater(seen, 0)

    def test_cooldown_check_leaves_lock_untouched(self):
        self.prepare(self.ROOT_RULE); lock = (self.suite / 'upstream.lock.json').read_bytes()
        for c in ('auto', 'check'): self.assertIn('OK', self.cmd(c))
        self.assertIn('Đã kiểm tra gần đây', self.cmd('auto'))
        self.assertEqual((self.suite / 'upstream.lock.json').read_bytes(), lock); self.assertNotIn(b'lastCheckedAt', lock)

    def test_registry_excludes_copied_articles(self):
        reg = json.loads((ROOT / 'sources.registry.json').read_text(encoding='utf-8-sig')); item = next(x for x in reg['skillsUpstream'] if x['id'] == 'cuongducle-viet-humanize')
        self.assertEqual(item['exclude'], ['corpus', 'research'])
        for x in item['exclude']: self.assertFalse((ROOT / item['targetGroup'] / 'viet-humanize' / x).exists())


if __name__ == '__main__':
    unittest.main()
