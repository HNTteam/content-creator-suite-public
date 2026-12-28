#!/usr/bin/env node
/**
 * Lấy lời và nhịp từ video mẫu cho hướng `clone-video-mau`.
 *
 *   npm run clone:sample -- E003 --video "D:\mau\video.mp4"
 *   npm run clone:sample -- E003 --video "https://www.tiktok.com/..." --id M02
 *   npm run clone:sample -- E003 --transcript loi.srt --source "https://..."
 *
 * Video/link: tải bằng yt-dlp (chỉ với link), tách lời bằng scripts/voice-align.py của bộ Edit (faster-whisper),
 * chụp bảng khung hình bằng ffmpeg, rồi ghi vào engine bằng lệnh `sample`.
 * Có sẵn lời (.srt .vtt .txt .json) thì bỏ qua bước tách lời.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { applyBinPaths, ensureWired, findEditSuite, findPython, readJson, suiteRoot } from './lib/paths.mjs';

function fail(message) {
  console.error(`[clone-sample] ${message}`);
  process.exit(1);
}

const VALUE_FLAGS = ['video', 'transcript', 'id', 'source', 'title', 'rights', 'note', 'lang', 'model', 'seconds', 'root', 'suite'];

function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    if (!argv[i].startsWith('--')) {
      out._.push(argv[i]);
      continue;
    }
    const key = argv[i].slice(2);
    if (!VALUE_FLAGS.includes(key)) fail(`Không có tùy chọn --${key}. Dùng: ${VALUE_FLAGS.map((f) => `--${f}`).join(' ')}`);
    if (argv[i + 1] === undefined || argv[i + 1].startsWith('--')) fail(`--${key} cần một giá trị.`);
    out[key] = argv[i + 1];
    i += 1;
  }
  return out;
}

const args = parseArgs(process.argv.slice(2));
const project = args._[0];
if (!project || !/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(project)) fail('Cần mã tập, ví dụ: npm run clone:sample -- E003 --video <file hoặc link>');
if (Boolean(args.video) === Boolean(args.transcript)) fail('Chọn đúng một trong hai: --video <file hoặc link> hoặc --transcript <file lời>.');
const sampleId = args.id || 'M01';
if (!/^M0[1-5]$/.test(sampleId)) fail('--id phải là M01 đến M05.');

ensureWired();
const editSuite = args.suite ? path.resolve(args.suite) : findEditSuite();
if (args.video && !editSuite) fail('Chưa tìm thấy bộ Edit (video-skills-suite) để tách lời. Đặt nó gần thư mục này, hoặc đưa lời có sẵn bằng --transcript.');
const editLocal = editSuite ? readJson(path.join(editSuite, 'workspace.local.json')) : {};
applyBinPaths(editLocal.binPaths);
const root = path.resolve(args.root || path.join(suiteRoot, 'ice-workspace'));
const projectDir = path.join(root, 'projects', project);
if (!fs.existsSync(path.join(projectDir, 'state.json'))) fail(`Chưa có tập ${project}. Chạy trước: npm run ice -- new ${project} --profile cung-va-cau`);

const env = { ...process.env, PYTHONUTF8: '1' };

function run(cmd, cmdArgs, options = {}) {
  return spawnSync(cmd, cmdArgs, { encoding: 'utf8', env, maxBuffer: 64 * 1024 * 1024, ...options });
}

// Ưu tiên Python của bộ Edit vì faster-whisper được cài ở đó
const editPython = editLocal.pythonBin && run(editLocal.pythonBin, ['--version']).status === 0 ? { cmd: editLocal.pythonBin, prefix: [] } : null;
const python = editPython || findPython() || fail('Không tìm thấy Python 3.9+. Chạy "node install.mjs" để tự cài.');
const py = (pyArgs, options) => run(python.cmd, [...python.prefix, ...pyArgs], options);
const mediaDir = path.join(projectDir, 'samples', 'media');

function download(url) {
  if (py(['-m', 'yt_dlp', '--version']).status !== 0) {
    fail('Chưa có yt-dlp để tải link. Cài một lần: python -m pip install -U yt-dlp. Hoặc tự tải video về rồi dùng --video <file>.');
  }
  console.log('[clone-sample] Đang tải video mẫu (tối đa 480p, chỉ để phân tích)...');
  const res = py([
    '-m', 'yt_dlp', '--no-playlist', '--no-progress', '--force-overwrites', '--encoding', 'utf-8',
    '-f', 'bv*[height<=480]+ba/b[height<=480]/bv*+ba/b', '--merge-output-format', 'mp4',
    '-o', path.join(mediaDir, `${sampleId}.%(ext)s`),
    '--no-simulate', '--print', '%(title)s', '--print', 'after_move:filepath', '--', url,
  ], { stdio: ['ignore', 'pipe', 'inherit'] });
  const lines = (res.stdout || '').split(/\r?\n/).filter(Boolean);
  const file = lines.at(-1);
  if (res.status !== 0 || !file || !fs.existsSync(file)) fail('Không tải được link này. Hãy tự tải video về rồi dùng --video <file>.');
  return { file, title: lines.length > 1 ? lines[0] : '' };
}

function contactSheets(file) {
  for (const old of fs.readdirSync(mediaDir).filter((f) => f.startsWith(`${sampleId}-sheet-`))) fs.rmSync(path.join(mediaDir, old));
  const pattern = path.join(mediaDir, `${sampleId}-sheet-%02d.jpg`);
  run('ffmpeg', ['-v', 'error', '-y', '-i', file, '-an', '-vf', 'fps=1/2,scale=320:-2,tile=4x3', '-q:v', '4', pattern]);
  return fs.readdirSync(mediaDir).filter((f) => f.startsWith(`${sampleId}-sheet-`)).sort().map((f) => path.join(mediaDir, f));
}

let transcript = args.transcript && path.resolve(args.transcript);
let title = args.title || '';
let source = args.source || args.video || path.basename(args.transcript);
let sheets = [];

if (args.video) {
  fs.mkdirSync(mediaDir, { recursive: true });
  let file;
  if (/^https?:\/\//i.test(args.video)) {
    const got = download(args.video);
    file = got.file;
    title = title || got.title;
  } else {
    file = path.resolve(args.video);
    if (!fs.existsSync(file)) fail(`Không thấy file video: ${file}`);
  }
  const align = path.join(editSuite, 'scripts', 'voice-align.py');
  if (!fs.existsSync(align)) fail(`Không thấy công cụ tách lời của bộ Edit: ${align}. Hãy đưa lời có sẵn bằng --transcript.`);
  transcript = path.join(mediaDir, `${sampleId}.words.json`);
  console.log('[clone-sample] Đang tách lời (lần đầu có thể phải tải model)...');
  const res = py([align, '--audio', file, '--out', transcript, '--lang', args.lang || 'vi', '--model', args.model || 'small'], { stdio: 'inherit' });
  if (res.status !== 0) fail('Tách lời không thành công, xem lỗi ở trên. Có thể đưa lời có sẵn bằng --transcript.');
  sheets = contactSheets(file);
} else if (!fs.existsSync(transcript)) {
  fail(`Không thấy file lời: ${transcript}`);
}

const iceArgs = [path.join(suiteRoot, 'engine', 'ice.py'), '--root', root, 'sample', project, transcript, '--id', sampleId, `--source=${source}`];
for (const key of ['rights', 'note', 'seconds']) if (args[key]) iceArgs.push(`--${key}=${args[key]}`);
if (title) iceArgs.push(`--title=${title}`);
const saved = py(iceArgs, { stdio: 'inherit' });
if (saved.status !== 0) process.exit(saved.status ?? 1);
if (sheets.length) console.log(`[clone-sample] Bảng khung hình (mỗi 2 giây một khung):\n${sheets.map((s) => `  ${s}`).join('\n')}`);
