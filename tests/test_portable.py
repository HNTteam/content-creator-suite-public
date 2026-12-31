"""Đặt bộ Content ở đâu cũng dùng được: tự tìm bộ Edit, tự nối lại khi đổi chỗ."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Không bao giờ ghi vào ~/.editor-suites.json thật khi chạy test
POINTER = Path(tempfile.mkdtemp()) / 'suites.json'
os.environ['EDITOR_SUITES_FILE'] = str(POINTER)
KEEP_OUT = shutil.ignore_patterns('private', 'ice-workspace', 'workspace.local.json', '.sync-state.json', '.sync-log.txt', '_cap-nhat-sao-luu', '_backup', '__pycache__', '.claude', '.agents', '.cursor', 'node_modules', '.git')


def is_link(p):
    # os.path.islink không nhận junction của Windows
    return os.path.islink(p) or bool(getattr(os.lstat(p), 'st_reparse_tag', 0))


@unittest.skipUnless(shutil.which('node'), 'cần Node')
class PortableTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name).resolve() / 'Thư mục mới'
        self.suite = self.base / 'Bộ Content'
        shutil.copytree(ROOT, self.suite, ignore=KEEP_OUT)
        POINTER.unlink(missing_ok=True)

    def tearDown(self):
        # Gỡ liên kết trước, để không bao giờ xóa xuyên qua junction
        for link in self.base.glob('**/.claude/skills/*'):
            if is_link(link):
                os.rmdir(link) if os.name == 'nt' else os.unlink(link)
        self.tmp.cleanup()

    def node(self, *args, ok=True):
        env = {k: v for k, v in os.environ.items() if k != 'VIDEO_SKILLS_SUITE'}
        env['PYTHONUTF8'] = '1'
        r = subprocess.run(['node', *map(str, args)], cwd=self.base, env=env, capture_output=True, text=True, encoding='utf-8')
        if ok:
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r

    def edit_suite(self, where):
        (where / 'scripts').mkdir(parents=True)
        (where / 'scripts' / 'pipeline.mjs').write_text('', encoding='utf-8')
        (where / 'package.json').write_text('{"name":"video-skills-suite"}', encoding='utf-8')
        return where

    def install(self, *args):
        return self.node(self.suite / 'install.mjs', '--offline', '--skip-system', *args)

    def local(self):
        return json.loads((self.suite / 'workspace.local.json').read_text(encoding='utf-8'))

    def located(self):
        return self.node(self.suite / 'scripts' / 'edit-suite.mjs').stdout.strip()

    def assert_links_ok(self):
        skills = self.suite / '.claude' / 'skills'
        names = list(skills.iterdir())
        self.assertTrue(names)
        for s in names:
            self.assertTrue((s / 'SKILL.md').is_file(), s)

    def test_no_hardcoded_drive_in_docs(self):
        for name in ['MASTER_PROMPT_VI.md', 'README.md', 'SYSTEM_GUIDE_VI.md', 'install.mjs', 'engine/ice.py']:
            self.assertNotIn('D:\\HCT', (ROOT / name).read_text(encoding='utf-8'), name)

    def test_renamed_edit_suite_is_found(self):
        edit = self.edit_suite(self.base / 'Phòng dựng' / 'edit-cua-toi')
        self.install()
        self.assertEqual(Path(self.located()), edit)
        self.assertEqual((self.suite / self.local()['videoSuite']).resolve(), edit)

    def test_commands_follow_paths_and_keep_user_edits(self):
        edit = self.edit_suite(self.base / 'Edit đổi tên')
        template = edit / 'scripts/claude/edit.md'
        template.parent.mkdir()
        template.write_text('Edit {{suite}}', encoding='utf-8')
        self.install('--workspace', self.base)
        commands = self.base / '.claude/commands'
        content = commands / 'content.md'
        self.assertIn('--prefix "Bộ Content"', content.read_text(encoding='utf-8'))
        self.assertIn('Edit Edit đổi tên', (commands / 'edit.md').read_text(encoding='utf-8'))
        content.write_text('lệnh riêng', encoding='utf-8')
        (commands / 'edit.md').unlink()
        self.install('--workspace', self.base)
        self.assertEqual(content.read_text(encoding='utf-8'), 'lệnh riêng')
        self.assertTrue((commands / 'edit.md').is_file())

    def test_missing_edit_suite_does_not_block_install(self):
        self.install()
        self.assert_links_ok()
        self.assertEqual(self.node(self.suite / 'scripts' / 'edit-suite.mjs', ok=False).returncode, 1)

    def test_explicit_edit_suite_is_remembered(self):
        self.edit_suite(self.base / 'video-skills-suite')
        far = self.edit_suite(self.base / 'a' / 'b' / 'c' / 'edit')
        self.install('--video-suite', far)
        self.assertEqual(Path(self.located()), far)

    def test_wrong_edit_suite_is_rejected(self):
        self.assertNotEqual(self.node(self.suite / 'install.mjs', '--offline', '--skip-system', '--video-suite', self.base, ok=False).returncode, 0)

    def test_moved_folder_relinks_itself(self):
        self.install()
        state = self.suite / 'ice-workspace' / 'giu-lai.txt'
        state.parent.mkdir(exist_ok=True)
        state.write_text('du lieu', encoding='utf-8')
        moved = self.base / 'Chỗ khác' / 'CC'
        moved.parent.mkdir()
        self.suite.rename(moved)
        self.suite = moved
        r = self.node(moved / 'scripts' / 'ice-runner.mjs', '--offline', 'new', 'E001')
        self.assertIn('tự nối lại', r.stderr)
        self.assertEqual(self.local()['suiteRoot'], str(moved))
        self.assert_links_ok()
        self.assertEqual((moved / 'ice-workspace' / 'giu-lai.txt').read_text(encoding='utf-8'), 'du lieu')
        self.assertTrue((moved / '00-orchestrator' / 'ice-guided-workflow' / 'SKILL.md').is_file())
        again = self.node(moved / 'scripts' / 'ice-runner.mjs', '--offline', 'status', 'E001')
        self.assertNotIn('tự nối lại', again.stderr)

    def test_install_does_not_change_tracked_files(self):
        # Mỗi máy một kiểu (có / không có bộ Edit, ít nền tảng hơn): file nằm trong git phải y nguyên
        names = ['AGENTS.md', 'CLAUDE.md', 'upstream.lock.json']
        want = {n: (ROOT / n).read_bytes() for n in names}
        self.install()
        self.assertEqual({n: (self.suite / n).read_bytes() for n in names}, want)
        self.edit_suite(self.base / 'edit-cua-toi')
        shutil.copytree(self.suite / '05-qa-and-editorial-memory' / 'ice-editorial-qa', self.suite / '05-qa-and-editorial-memory' / 'skill-rieng')
        self.install('--platform', 'claude')
        self.assertEqual({n: (self.suite / n).read_bytes() for n in names}, want)

    def test_auto_sync_on_by_default_and_can_be_turned_off(self):
        mark = self.suite / 'da-dong-bo.txt'
        (self.suite / 'scripts' / 'sync-upstream.mjs').write_text(f"import fs from 'node:fs'; fs.appendFileSync({json.dumps(str(mark))}, 'x');", encoding='utf-8')
        ice = lambda *a: self.node(self.suite / 'scripts' / 'ice-runner.mjs', *a, 'history')
        self.node(self.suite / 'install.mjs', '--skip-system'); ice()
        self.assertEqual(mark.read_text(), 'xx'); self.assertIs(self.local()['autoSync'], True)
        ice('--offline'); self.install(); self.assertEqual(mark.read_text(), 'xx')
        self.install('--no-auto-sync'); self.install('--relink'); self.node(self.suite / 'install.mjs', '--skip-system'); ice()
        self.assertEqual(mark.read_text(), 'xx'); self.assertIs(self.local()['autoSync'], False)
        self.install('--auto-sync'); ice(); self.assertEqual(mark.read_text(), 'xxx')

    def install_with_edit(self, *args):
        # Không dùng --offline: cờ đó cố ý bỏ qua việc tải bộ Edit. --no-auto-sync để test không ra mạng.
        return self.node(self.suite / 'install.mjs', '--skip-system', '--no-auto-sync', '--with-edit', *args)

    def fake_partner(self):
        """Thay riêng bước tải mạng bằng kho giả; phần kiểm nguồn GitHub do scripts/tests/security.test.mjs lo."""
        src = self.edit_suite(self.base / 'kho' / 'sau' / 'xa' / 'nguon') # xa để không bị nhận là bộ Edit có sẵn
        (src / 'install.mjs').write_text("import fs from 'node:fs'; fs.appendFileSync('da-cai.txt', process.argv.slice(2).join(' ') + ';'); if (fs.existsSync('cho-xong')) fs.writeFileSync('workspace.local.json', '{}');", encoding='utf-8')
        lib = self.suite / 'scripts' / 'lib' / 'safe-github.mjs'; code = lib.read_text(encoding='utf-8')
        head = 'export function installPartner(url,kind,dest) {'
        self.assertEqual(code.count(head), 1)
        log = self.base / 'da-tai.txt'
        lib.write_text(code.replace(head, f"{head}\n  assertSuite(url,kind);\n  fs.appendFileSync({json.dumps(str(log))}, kind+' '+url+';');\n  fs.cpSync({json.dumps(str(src))}, dest, {{recursive:true}});\n  return;"), encoding='utf-8')
        return log

    def test_with_edit_downloads_the_edit_suite_once(self):
        log = self.fake_partner(); edit = self.base / 'video-skills-suite'
        for _ in range(2): self.install_with_edit()
        self.assertEqual((edit / 'da-cai.txt').read_text(), '--yes;--yes;') # chưa cài xong thì lần sau cài tiếp
        (edit / 'cho-xong').write_text('')
        for _ in range(2): self.install_with_edit()
        self.assertEqual((edit / 'da-cai.txt').read_text(), '--yes;' * 3); self.assertEqual(Path(self.located()), edit)
        self.assertRegex(log.read_text(encoding='utf-8'), r'^video-skills https://github\.com/HNTteam/video-skills-suite-public\.git;$') # chỉ tải một lần

    def test_with_edit_offline_downloads_nothing(self):
        log = self.fake_partner(); self.install('--with-edit')
        self.assertFalse(log.exists()); self.assertFalse((self.base / 'video-skills-suite').exists()); self.assert_links_ok()

    def test_with_edit_failure_keeps_content_usable(self):
        r = self.install_with_edit('--edit-repo', self.base / 'khong-co.git') # nguồn lạ bị chặn trước khi ra mạng
        self.assertIn('chưa cài xong bộ Edit', r.stderr); self.assertFalse((self.base / 'video-skills-suite').exists()); self.assert_links_ok()

    def test_other_workspace_keeps_its_own_agents_file(self):
        ws = self.base / 'du-an'
        ws.mkdir()
        (ws / 'CLAUDE.md').write_text('luật riêng', encoding='utf-8')
        edit = '<!-- video-skills-suite:start -->\nluật dựng\n<!-- video-skills-suite:end -->\n'
        (ws / 'AGENTS.md').write_text(edit, encoding='utf-8')
        for _ in range(2): self.install('--workspace', ws)
        for name, mine in (('CLAUDE.md', 'luật riêng'), ('AGENTS.md', edit)):
            t = (ws / name).read_text(encoding='utf-8')
            self.assertTrue(t.startswith(mine)); self.assertEqual(t.count('content-creator-suite:start'), 1)

    def test_pointer_file_keeps_the_other_suite(self):
        edit = self.edit_suite(self.base.parent / 'cho-khac' / 'sau' / 'xa' / 'edit')
        POINTER.write_text(json.dumps({'edit': str(edit)}), encoding='utf-8'); self.install()
        self.assertEqual(json.loads(POINTER.read_text(encoding='utf-8')), {'edit': str(edit), 'content': str(self.suite)})
        self.assertEqual(Path(self.located()), edit)
        POINTER.write_text('{hong', encoding='utf-8'); self.install(); self.assertEqual(POINTER.read_text(encoding='utf-8'), '{hong')

    def test_setup_reports_one_result_line(self):
        setup = lambda s, *a: self.node(s / 'scripts' / 'setup.mjs', '--offline', '--skip-system', *a, ok=False)
        last = lambda r: r.stdout.strip().splitlines()[-1]
        r = setup(self.suite); self.assertEqual((r.returncode, last(r)), (0, 'KẾT QUẢ: CÀI MỚI OK')); self.assertIn('zip', r.stdout)
        two = self.base / 'ban-hai'; shutil.copytree(ROOT, two, ignore=KEEP_OUT)
        r = setup(two); self.assertEqual(r.returncode, 1); self.assertIn(str(self.suite), last(r)); self.assertFalse((two / 'workspace.local.json').exists())
        r = setup(two, '--new-copy'); self.assertEqual(last(r), 'KẾT QUẢ: CÀI MỚI OK')


if __name__ == '__main__':
    unittest.main()
