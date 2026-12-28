/**
 * Tự nhận vị trí của bộ Content, bộ Edit (video-skills-suite) và Python.
 * Không có đường dẫn ghi cứng: đặt hoặc chuyển thư mục đi đâu cũng dùng được.
 *
 * Thứ tự tìm bộ Edit:
 *   1. biến môi trường VIDEO_SKILLS_SUITE
 *   2. vị trí đã lưu trong workspace.local.json
 *   3. defaultWorkspacePaths.videoSuite trong pipeline.config.json (mặc định: nằm cạnh bộ Content)
 *   4. file con trỏ ~/.editor-suites.json (hai bộ ghi vị trí của mình vào đó khi cài)
 *   5. quét các thư mục quanh bộ Content (tối đa 3 cấp cha, mỗi cấp nhìn xuống 2 tầng)
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

export const suiteRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
export const localConfigPath = path.join(suiteRoot, 'workspace.local.json');

const SKIP_DIRS = new Set(['node_modules', '_backup', 'AppData', 'Windows', 'Program Files', 'Program Files (x86)', 'ProgramData', '$Recycle.Bin']);

export function readJson(file, fallback = {}) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, ''));
  } catch {
    return fallback;
  }
}

/** ~/.editor-suites.json: {"edit": "...", "content": "..."}, để AI tìm được bản đã cài thay vì tải bản thứ hai. */
export const pointerPath = process.env.EDITOR_SUITES_FILE || path.join(os.homedir(), '.editor-suites.json');
export const readPointers = () => readJson(pointerPath);

/** Chỉ ghi khóa "content", giữ nguyên khóa của bộ Edit. */
export function writePointer() {
  const raw = fs.existsSync(pointerPath) ? readJson(pointerPath, null) : {};
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) { console.warn(`  WARN ${pointerPath} không đọc được, giữ nguyên.`); return; }
  if (raw.content === suiteRoot) return;
  const tmp = `${pointerPath}.${process.pid}.tmp`;
  try {
    fs.writeFileSync(tmp, `${JSON.stringify({ ...raw, content: suiteRoot }, null, 2)}\n`, 'utf8');
    fs.renameSync(tmp, pointerPath);
  } catch (e) {
    fs.rmSync(tmp, { force: true });
    console.warn(`  WARN chưa ghi được ${pointerPath}: ${e.message}`);
  }
}

export function isEditSuite(dir) {
  return fs.existsSync(path.join(dir, 'scripts', 'pipeline.mjs')) && readJson(path.join(dir, 'package.json')).name === 'video-skills-suite';
}

function subDirs(dir) {
  try {
    return fs.readdirSync(dir, { withFileTypes: true })
      .filter((d) => d.isDirectory() && !d.name.startsWith('.') && !SKIP_DIRS.has(d.name))
      .map((d) => path.join(dir, d.name));
  } catch {
    return [];
  }
}

function scanForEditSuite() {
  let base = suiteRoot;
  for (let level = 0; level < 3; level += 1) {
    const parent = path.dirname(base);
    if (parent === base) break;
    base = parent;
    const children = subDirs(base);
    const found = children.find(isEditSuite) || children.flatMap(subDirs).find(isEditSuite);
    if (found) return found;
  }
  return null;
}

/** Trả về đường dẫn tuyệt đối của bộ Edit, hoặc null khi máy chưa có. */
export function findEditSuite() {
  const known = [
    process.env.VIDEO_SKILLS_SUITE,
    readJson(localConfigPath).videoSuite,
    readJson(path.join(suiteRoot, 'pipeline.config.json')).defaultWorkspacePaths?.videoSuite,
    readPointers().edit,
  ];
  for (const candidate of known) {
    if (!candidate) continue;
    const dir = path.resolve(suiteRoot, candidate);
    if (isEditSuite(dir)) return dir;
  }
  return scanForEditSuite();
}

/** Thêm các thư mục chương trình đã ghi lúc cài (terminal cũ chưa nhận PATH mới). */
export function applyBinPaths(extra = []) {
  const key = Object.keys(process.env).find((k) => k.toLowerCase() === 'path') || 'PATH';
  const current = (process.env[key] || '').split(path.delimiter);
  const add = [...(readJson(localConfigPath).binPaths || []), ...extra].filter((p) => p && fs.existsSync(p) && !current.includes(p));
  if (add.length) process.env[key] = [...add, ...current].filter(Boolean).join(path.delimiter);
}

export function pythonVersion(cmd, prefix = []) {
  const res = spawnSync(cmd, [...prefix, '-c', 'import sys;print("%d.%d"%sys.version_info[:2])'], { encoding: 'utf8' });
  const m = res.status === 0 && (res.stdout || '').match(/^(\d+)\.(\d+)/);
  return m && (Number(m[1]) > 3 || (Number(m[1]) === 3 && Number(m[2]) >= 9)) ? m[0] : null;
}

/** Tìm Python >= 3.9; trả về { cmd, prefix, version } hoặc null. */
export function findPython() {
  const candidates = [[readJson(localConfigPath).pythonBin, []], ['python', []], ['py', ['-3']], ['python3', []]];
  if (process.platform === 'win32' && process.env.LOCALAPPDATA) {
    const base = path.join(process.env.LOCALAPPDATA, 'Programs', 'Python');
    for (const dir of subDirs(base).sort().reverse()) candidates.push([path.join(dir, 'python.exe'), []]);
  }
  for (const [cmd, prefix] of candidates) {
    const version = cmd && pythonVersion(cmd, prefix);
    if (version) return { cmd, prefix, version };
  }
  return null;
}

/**
 * Thư mục vừa được chuyển chỗ hoặc chép sang máy khác thì tự nối lại liên kết (không cần mạng).
 * Gọi ở đầu các lệnh hằng ngày.
 */
export function ensureWired() {
  const local = readJson(localConfigPath);
  if (local.suiteRoot === suiteRoot) return;
  console.error('[content-creator] Vị trí thư mục đã đổi hoặc chưa cài — đang tự nối lại...');
  const res = spawnSync(process.execPath, [path.join(suiteRoot, 'install.mjs'), '--relink'], { stdio: ['ignore', 'ignore', 'inherit'] });
  if (res.status !== 0) console.error('[content-creator] Chưa nối lại được. Hãy chạy: node install.mjs');
}
