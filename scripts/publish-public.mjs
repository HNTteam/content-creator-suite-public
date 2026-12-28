#!/usr/bin/env node
/**
 * Đưa bản hiện tại lên kho CÔNG KHAI dưới dạng một commit, không kèm lịch sử của kho riêng.
 *
 *   npm run publish:public                 chạy thử: kiểm tra và liệt kê, không đẩy gì
 *   npm run publish:public -- --push       kiểm tra xong thì đẩy thật
 *   Tùy chọn: --remote <url>  --message "<mô tả>"
 *
 * Từ chối khi: còn thay đổi chưa commit, có file cấm, thấy khóa bí mật hoặc email cá nhân, test lỗi.
 * Không bao giờ force-push.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const argOf = (f) => (args.includes(f) ? args[args.indexOf(f) + 1] : null);
const push = args.includes('--push');
const remote = argOf('--remote') || 'https://github.com/HNTteam/content-creator-suite-public.git';
const readJson = (f) => JSON.parse(fs.readFileSync(path.join(root, f), 'utf8').replace(/^\uFEFF/, ''));

function git(a, opts = {}) {
  const r = spawnSync('git', ['-c', 'core.quotepath=off', '-C', root, ...a], {
    encoding: opts.raw ? undefined : 'utf8', input: opts.input, maxBuffer: 512 * 1024 * 1024,
    // Không bật cửa sổ đăng nhập khi chỉ đọc kho công khai
    env: opts.login ? process.env : { ...process.env, GIT_TERMINAL_PROMPT: '0', GCM_INTERACTIVE: 'never' },
  });
  return { ok: r.status === 0, out: opts.raw ? r.stdout : (r.stdout || '').trim(), err: String(r.stderr || r.error?.message || '').trim() };
}
function must(a, opts) {
  const r = git(a, opts);
  if (!r.ok) stop([`git ${a[0]} lỗi: ${r.err}`]);
  return r.out;
}
function stop(reasons) {
  console.error('\nDỪNG, chưa đẩy gì:');
  for (const r of reasons) console.error(`  - ${r}`);
  process.exit(1);
}

// 1. Cây làm việc sạch
const dirty = must(['status', '--porcelain']);
if (dirty) stop([`còn thay đổi chưa commit:\n${dirty.split('\n').slice(0, 15).join('\n')}`]);

// 2. File cấm
const excluded = readJson('sources.registry.json').skillsUpstream.flatMap((s) => (s.exclude || []).flatMap((x) =>
  s.syncRules.filter((r) => r.destName).map((r) => `${s.targetGroup}/${r.destName}/${x}/`)));
const BANNED = [
  [/^(private|ice-workspace|_backup|_cap-nhat-sao-luu|\.claude|\.agents|\.cursor)\//i, 'thư mục riêng'],
  [/(^|\/)(workspace\.local\.json|\.sync-state\.json|\.sync-log\.txt)$/i, 'cấu hình máy'],
  [/\.(mp4|mov|mkv|avi|webm|m4v|mp3|wav|m4a|flac|ogg|aac|opus)$/i, 'video/âm thanh'],
  [/(^|\/)\.env($|\.)|\.(pem|key|p12|pfx)$|(^|\/)id_(rsa|ed25519)/i, 'khóa bí mật'],
];
const entries = must(['ls-tree', '-r', '-z', 'HEAD']).split('\0').filter(Boolean).map((l) => {
  const [meta, file] = l.split('\t');
  return { sha: meta.split(' ')[2], file };
});
const problems = [];
for (const { file } of entries) {
  const why = BANNED.find(([re]) => re.test(file))?.[1] || (excluded.some((x) => file.startsWith(x)) ? 'nội dung đã loại trong registry' : null);
  if (why) problems.push(`${file} (${why})`);
}

// 3. Khóa, email cá nhân, đường dẫn có tên người dùng, bản riêng lọt ra
const SECRETS = [
  [/gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{24,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|hf_[A-Za-z0-9]{25,}|xox[abprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY/, 'giống khóa bí mật'],
  [/[A-Za-z0-9._%+-]+@(gmail|googlemail|yahoo|ymail|outlook|hotmail|live|icloud|me|proton|protonmail)\.[a-z.]{2,}/i, 'email cá nhân'],
  [/[A-Za-z]:[\\/]+Users[\\/]+(?!<|\.|%|\$|you\b|user\b|name\b|username\b)[\w.-]+/i, 'đường dẫn có tên người dùng'],
];
const listing = must(['cat-file', '--batch'], { raw: true, input: `${entries.map((e) => e.sha).join('\n')}\n` });
let pos = 0;
const contents = new Map();
for (const { sha, file } of entries) {
  const eol = listing.indexOf(10, pos);
  const size = Number(listing.toString('utf8', pos, eol).split(' ')[2]);
  const body = listing.subarray(eol + 1, eol + 1 + size);
  pos = eol + 1 + size + 1;
  contents.set(file, body);
  const lines = body.toString('utf8').split('\n');
  for (const [re, why] of SECRETS) {
    const n = lines.findIndex((l) => re.test(l));
    if (n >= 0) problems.push(`${file}:${n + 1} (${why})`); // không in giá trị
  }
  const mine = path.join(root, 'private', file);
  if (fs.existsSync(mine) && fs.readFileSync(mine).equals(body)) problems.push(`${file} (trùng bản riêng trong private/)`);
}
const author = must(['var', 'GIT_AUTHOR_IDENT']).match(/<([^>]*)>/)?.[1] || '';
if (!/@users\.noreply\.github\.com$/.test(author)) problems.push('email tác giả của git không phải địa chỉ noreply của GitHub');
if (problems.length) stop(problems);

// 4. Test
console.log('Đang chạy test...');
const test = spawnSync(process.execPath, [path.join(root, 'scripts', 'run-tests.mjs')], { cwd: root, encoding: 'utf8' });
if (test.status !== 0) stop([`test lỗi:\n${`${test.stdout}${test.stderr}`.slice(-3000)}`]);
if (must(['status', '--porcelain'])) stop(['test làm thay đổi file trong kho']);

// 5. Dựng một commit trên main của kho công khai
const reader = ['-c', 'credential.helper='];
const ls = git([...reader, 'ls-remote', remote, 'refs/heads/main']);
let parent = null;
if (!ls.ok) {
  if (push) stop([`không đọc được kho công khai ${remote} (đã tạo chưa, đã để Public chưa?)`]);
  console.log(`\nChưa đọc được ${remote}. Chạy thử như lần đăng đầu tiên.`);
} else if (ls.out) {
  parent = ls.out.split(/\s/)[0];
  must([...reader, 'fetch', '--no-tags', '--no-write-fetch-head', remote, parent]);
}
const tree = must(['rev-parse', 'HEAD^{tree}']);
const version = contents.get('VERSION')?.toString('utf8').trim();
const message = argOf('--message') || `Content Creator v${version}`;

console.log(`\n=== BẢN SẼ CÔNG KHAI: v${version} ===`);
console.log(`Kho: ${remote}`);
console.log(`Thông điệp commit (công khai): ${message}`);
console.log(`Tổng: ${entries.length} file, ${(([...contents.values()].reduce((n, b) => n + b.length, 0)) / 1048576).toFixed(1)} MB`);
if (parent) {
  const diff = must(['diff', '--name-status', '--no-renames', parent, tree]);
  if (!diff) { console.log('\nKho công khai đã giống bản này, không cần đẩy.'); process.exit(0); }
  console.log(`\nThay đổi so với kho công khai:\n${diff.split('\n').map((l) => `  ${l}`).join('\n')}`);
} else {
  const groups = {};
  for (const { file } of entries) { const g = file.includes('/') ? `${file.split('/')[0]}/` : file; groups[g] = (groups[g] || 0) + 1; }
  console.log(`\nLần đầu, toàn bộ là file mới:\n${Object.entries(groups).map(([g, n]) => `  ${g}${n > 1 || g.endsWith('/') ? ` (${n})` : ''}`).join('\n')}`);
}
const lessons = new Set();
for (const [file, body] of contents) {
  if (!file.endsWith('/SKILL.md')) continue;
  const block = body.toString('utf8').match(/<!-- lessons:start -->([\s\S]*?)<!-- lessons:end -->/)?.[1] || '';
  for (const l of block.split(/\r?\n/)) if (l.startsWith('- ')) lessons.add(l);
}
console.log(`\nBài học sẽ công khai (${lessons.size}):\n${[...lessons].map((l) => `  ${l}`).join('\n') || '  (không có)'}`);

if (!push) { console.log('\nCHẠY THỬ: đã qua mọi kiểm tra, chưa đẩy gì. Đẩy thật: npm run publish:public -- --push'); process.exit(0); }
const commit = must(['commit-tree', tree, ...(parent ? ['-p', parent] : []), '-m', message]);
const pushed = git(['push', remote, `${commit}:refs/heads/main`], { login: true });
if (!pushed.ok) stop([`đẩy không được (không ghi đè gì): ${pushed.err}`]);
console.log(`\nĐã đẩy ${commit.slice(0, 7)} lên ${remote}`);
