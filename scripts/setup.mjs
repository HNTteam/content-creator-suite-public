#!/usr/bin/env node
/**
 * Lệnh vào duy nhất cho người và AI Agent: setup.cmd (Windows) hoặc bash setup.sh (macOS/Linux).
 *   chưa cài            -> cài
 *   đã cài, có .git     -> cập nhật rồi chạy lại bộ cài
 *   đã cài, bản zip     -> chạy lại bộ cài, báo là không cập nhật được
 * Tùy chọn: --with-edit (kèm bộ Edit), --offline, --skip-system, --new-copy (cố ý cài bản thứ hai)
 * Dòng cuối luôn là "KẾT QUẢ: CÀI MỚI OK | CẬP NHẬT OK | CẦN XỬ LÝ: ..."; mã thoát 0 khi OK.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { localConfigPath, readJson, readPointers, suiteRoot } from './lib/paths.mjs';

const args = process.argv.slice(2);
function finish(text, ok) {
  console.log(`\nKẾT QUẢ: ${text}`);
  process.exit(ok ? 0 : 1);
}
const run = (script, extra) => spawnSync(process.execPath, [path.join(suiteRoot, script), ...extra], { cwd: suiteRoot, stdio: 'inherit' }).status === 0;

const installed = readJson(localConfigPath).suiteRoot === suiteRoot;
const hasGit = fs.existsSync(path.join(suiteRoot, '.git'));
const other = readPointers().content;
const isSuite = (d) => readJson(path.join(d, 'package.json')).name === 'hct-content-creator-suite' && fs.existsSync(path.join(d, 'workspace.local.json'));
if (!installed && other && path.resolve(other) !== suiteRoot && isSuite(other) && !args.includes('--new-copy')) {
  finish(`CẦN XỬ LÝ: máy đã có bộ Content tại "${other}". Chạy setup trong thư mục đó để cập nhật. Cố ý cài thêm bản này thì thêm --new-copy.`, false);
}
const rest = args.filter((a) => a !== '--new-copy');

if (installed && hasGit) {
  finish(...(run('scripts/update.mjs', rest) ? ['CẬP NHẬT OK', true] : ['CẦN XỬ LÝ: chưa cập nhật xong, làm theo dòng DỪNG hoặc CHƯA XONG ở trên.', false]));
}
if (!run('install.mjs', rest)) finish('CẦN XỬ LÝ: bộ cài báo lỗi, xem dòng FAIL hoặc MISS ở trên.', false);
if (!hasGit) console.log('\nBản tải dạng zip: dùng được nhưng không tự cập nhật bộ Content. Muốn cập nhật được, xem CAI-DAT-TU-GITHUB.md.');
finish('CÀI MỚI OK', true);
