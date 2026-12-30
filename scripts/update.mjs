#!/usr/bin/env node
/**
 * Một lệnh cập nhật bộ Content từ GitHub:  npm run update   (Windows: nhấp đúp cap-nhat.cmd)
 *
 *   --offline     sau khi kéo bản mới, không kéo thêm skill cộng đồng
 *   --only-self   không gọi bộ cập nhật của bộ Edit
 *
 * Chỉ fast-forward. Giữ nguyên private/, ice-workspace/, workspace.local.json và luật tự học của máy.
 * File skill cộng đồng do máy tự kéo thì trả về bản trong kho rồi kéo lại; file bạn tự sửa được cất vào _cap-nhat-sao-luu/.
 */
import crypto from 'node:crypto';
import {approvedOrigin,fetchMain,scanRevision} from './lib/safe-github.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { applyBinPaths, findEditSuite, findPython, readJson, suiteRoot as root } from './lib/paths.mjs';

applyBinPaths();
const args = process.argv.slice(2);
const publicUrl = readJson(path.join(root, 'pipeline.config.json')).repos?.content;
const nested = Boolean(process.env.SUITE_UPDATE_RUNNING); // được bộ Edit gọi: không gọi ngược lại

function git(...a) {
  const r = spawnSync('git', ['-c', 'core.quotepath=off', '-c', 'core.longpaths=true', '-C', root, ...a], {
    encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, env: { ...process.env, GIT_TERMINAL_PROMPT: '0' },
  });
  return { ok: r.status === 0, out: (r.stdout || '').replace(/\s+$/, ''), err: (r.stderr || r.error?.message || '').trim() };
}
function stop(reason, steps) {
  console.log(`\nDỪNG, chưa đổi gì: ${reason}`);
  steps.forEach((s, i) => console.log(`  ${i + 1}. ${s}`));
  process.exit(1);
}
const moveSteps = [
  `Đóng ứng dụng AI đang mở thư mục này, đổi tên "${root}" thành "${root}-cu" (không xóa).`,
  `git clone -c core.longpaths=true ${publicUrl}.git "${root}"`,
  `Chép "private" và "ice-workspace" từ "${root}-cu" sang thư mục mới (có cái nào chép cái đó).`,
  'Chạy bộ cài trong thư mục mới: install.cmd (Windows) hoặc bash install.sh.',
];

console.log(`=== CẬP NHẬT BỘ CONTENT: ${root}`);
if (!git('--version').ok) stop('máy chưa có Git.', ['Cài Git (Windows: winget install --id Git.Git -e), mở cửa sổ lệnh mới rồi chạy lại.']);
if (!fs.existsSync(path.join(root, '.git'))) stop('thư mục này không phải bản tải bằng git clone.', moveSteps);
const origin = git('remote', 'get-url', 'origin').out;
let remote;
try {
  const mode=approvedOrigin(root,'content-creator',origin,args.includes('--offline'));
  if(mode==='owner') {
    console.log('Máy chính dùng kho riêng, giữ thay đổi trên máy.');
    if(!args.includes('--offline')&&!args.includes('--skip-install')) {
      const r=spawnSync(process.execPath,[path.join(root,'scripts','sync-upstream.mjs'),'auto'],{cwd:root,stdio:'inherit'});
      if(r.status!==0)process.exit(1);
    }
    process.exit(0);
  }
  if(mode!=='local'&&args.includes('--offline')){console.log('Ngoại tuyến, giữ bản hiện tại.');process.exit(0)}
  remote=fetchMain(root,origin,mode==='local');
} catch(e){stop(e.message,[])}
const head=git('rev-parse','HEAD').out;

const BLOCK = /<!-- lessons:start -->[\s\S]*?<!-- lessons:end -->/;
const keyOf = (l) => l.match(/_\(key ([^;)]+);/)?.[1];
const ruleLines = (t) => (t.match(BLOCK)?.[0] || '').split(/\r?\n/).filter(keyOf);
const abs = (f) => path.join(root, f);

if (head === remote) {
  console.log('Đã là bản mới nhất.');
} else if (git('merge-base', '--is-ancestor', remote, head).ok) {
  stop('máy này có commit riêng, mới hơn bản trên GitHub.', ['Không cần cập nhật. Muốn về đúng bản GitHub thì nhờ người quản lý bộ này xem các commit riêng trước.']);
} else if (!git('merge-base', head, remote).ok) {
  stop('kho trên GitHub có lịch sử khác hẳn bản trên máy này.', moveSteps);
} else if (!git('merge-base', '--is-ancestor', head, remote).ok) {
  stop('máy này có commit riêng chưa có trên GitHub.', [`Xem các commit đó: git -C "${root}" log --oneline FETCH_HEAD..HEAD`, 'Muốn giữ: nhờ người quản lý gộp giúp. Muốn cài bản sạch cạnh đó: làm theo CAI-DAT-TU-GITHUB.md, mục "Chuyển dự án sang máy mới".']);
} else {
  try {scanRevision(root,head,remote,args.includes('--reviewed-commit')?args[args.indexOf('--reviewed-commit')+1]:null)}
  catch(e){stop(e.message,[])}
  pull();
}

function pull() {
  const synced = readJson(path.join(root, '.sync-state.json')).files || {};
  const same = (f) => synced[f] === crypto.createHash('sha1').update(fs.readFileSync(abs(f))).digest('hex');
  const backup = path.join(root, '_cap-nhat-sao-luu', new Date().toISOString().replace(/[:.]/g, '-'));
  const saved = []; // { file, keep }: keep = bạn tự sửa, cần giữ lại bản sao
  const save = (file, keep) => {
    const to = path.join(backup, file);
    fs.mkdirSync(path.dirname(to), { recursive: true });
    fs.copyFileSync(abs(file), to);
    saved.push({ file, keep });
  };
  const split = (s) => s.split('\0').filter(Boolean);
  const isFile = (f) => fs.statSync(abs(f), { throwIfNoEntry: false })?.isFile();

  // 1. Cất mọi file đã đổi so với bản trong kho
  const rules = new Map();
  for (const f of split(git('diff', '--name-only', '--no-renames', '-z', 'HEAD').out)) {
    if (!isFile(f)) continue;
    const mine = fs.readFileSync(abs(f), 'utf8');
    const base = spawnSync('git', ['-C', root, 'show', `HEAD:${f}`], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 }).stdout || '';
    if (f.endsWith('SKILL.md') && BLOCK.test(mine)) {
      const shipped = new Set(ruleLines(base).map(keyOf));
      const own = ruleLines(mine).filter((l) => !shipped.has(keyOf(l)));
      if (own.length) rules.set(f, own);
    }
    const onlyLessons = BLOCK.test(base) && base.replace(BLOCK, '') === mine.replace(BLOCK, '');
    save(f, !(onlyLessons || f === 'upstream.lock.json' || same(f)));
  }
  // 2. File chưa có trong kho nhưng trùng tên với file của bản mới
  const clash = split(git('diff', '--name-only', '--no-renames', '--diff-filter=A', '-z', 'HEAD', remote).out).filter(isFile);
  for (const f of clash) if (!saved.some((x) => x.file === f)) save(f, !same(f));

  // 3. Về đúng bản trong kho rồi tiến lên bản mới; lỗi thì trả lại như cũ
  const restore = () => {
    for (const { file } of saved) { fs.mkdirSync(path.dirname(abs(file)), { recursive: true }); fs.copyFileSync(path.join(backup, file), abs(file)); }
  };
  git('reset', '-q');
  const clean = git('checkout', '-q', '--', '.');
  if (clean.ok) for (const f of clash) fs.rmSync(abs(f), { force: true });
  const merged = clean.ok ? git('merge', '-q', '--ff-only', remote) : clean;
  if (!merged.ok) {
    restore();
    fs.rmSync(backup, { recursive: true, force: true });
    stop(`không ghi được bản mới, đã trả lại như cũ.\n  ${merged.err}`, ['Đóng ứng dụng AI đang mở thư mục này rồi chạy lại: npm run update']);
  }
  fs.rmSync(path.join(root, '.sync-state.json'), { force: true });

  // 4. Trả lại luật tự học của máy; lessons-sync gỡ các luật máy này đã thu hồi
  for (const [f, lines] of rules) {
    const text = isFile(f) ? fs.readFileSync(abs(f), 'utf8') : '';
    if (!BLOCK.test(text)) continue;
    const have = new Set(ruleLines(text).map(keyOf));
    const extra = lines.filter((l) => !have.has(keyOf(l)));
    if (extra.length) fs.writeFileSync(abs(f), text.replace(BLOCK, (b) => b.replace(/^_Chưa có\._\r?\n/m, '').replace('<!-- lessons:end -->', () => `${extra.join('\n')}\n<!-- lessons:end -->`)), 'utf8');
  }
  const projects = path.join(root, 'ice-workspace', 'projects');
  const py = findPython();
  if (py && fs.existsSync(projects)) {
    const profiles = new Set(fs.readdirSync(projects).map((d) => readJson(path.join(projects, d, 'state.json')).profile).filter(Boolean));
    for (const p of profiles) spawnSync(py.cmd, [...py.prefix, path.join(root, 'engine', 'ice.py'), '--root', path.join(root, 'ice-workspace'), 'lessons-sync', '--profile', p], { env: { ...process.env, PYTHONUTF8: '1' }, stdio: ['ignore', 'ignore', 'inherit'] });
  }

  // 5. Bản sao chỉ giữ lại phần người dùng tự sửa
  for (const { file, keep } of saved) if (!keep) fs.rmSync(path.join(backup, file), { force: true });
  const kept = saved.filter((x) => x.keep).map((x) => x.file);
  if (!kept.length) fs.rmSync(backup, { recursive: true, force: true });
  console.log(`Đã cập nhật ${head.slice(0, 7)} -> ${remote.slice(0, 7)} (bản ${fs.readFileSync(abs('VERSION'), 'utf8').trim()}).`);
  console.log(git('log', '--format=  - %s', `${head}..${remote}`).out);
  if (kept.length) console.log(`File bạn đã tự sửa được cất ở ${backup}:\n${kept.map((f) => `  - ${f}`).join('\n')}\n  Muốn dùng tiếp: chép định hướng riêng vào private/<cùng đường dẫn>.`);
}

const env = { ...process.env, SUITE_UPDATE_RUNNING: '1' };
let ok = args.includes('--skip-install') || spawnSync(process.execPath, [abs('install.mjs'), '--skip-system', '--keep', ...args.filter((a) => a === '--offline' || a === '--with-edit')], { cwd: root, stdio: 'inherit', env }).status === 0;

const edit = findEditSuite();
const editUpdater = edit && path.join(edit, 'scripts', 'update-from-github.mjs');
if (!nested && !args.includes('--only-self') && editUpdater && fs.existsSync(path.join(edit, '.git')) && fs.existsSync(editUpdater)) {
  console.log(`\n=== CẬP NHẬT BỘ EDIT: ${edit}`);
  if (spawnSync(process.execPath, [editUpdater, '--content', root], { cwd: edit, stdio: 'inherit', env }).status !== 0) {
    console.log('CẢNH BÁO: bộ Edit chưa cập nhật xong, xem dòng LỖI hoặc DỪNG ở trên. Bộ Content không bị ảnh hưởng.');
  }
}
console.log(ok ? '\nXONG. Mở lại phiên AI để nạp skill mới.' : '\nCHƯA XONG: bộ cài báo lỗi ở trên.');
process.exit(ok ? 0 : 1);
