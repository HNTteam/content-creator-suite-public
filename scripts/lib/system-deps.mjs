/**
 * Tự cài phần mềm còn thiếu cho bộ Content (gọi từ install.mjs).
 *   Python >= 3.9 : bắt buộc (engine/ice.py)
 *   Git           : nên có (cập nhật skill từ GitHub); thiếu thì dùng bản đang có
 *   yt-dlp        : tùy chọn (tải video mẫu từ link)
 * Đã có thì không cài lại. Cài không được chỉ cảnh báo, không làm hỏng cả bộ cài.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { applyBinPaths, findPython } from './paths.mjs';

const isWin = process.platform === 'win32';
const isMac = process.platform === 'darwin';
const works = (cmd, args = ['--version']) => spawnSync(cmd, args, { stdio: 'ignore' }).status === 0;
const show = (cmd, args) => spawnSync(cmd, args, { stdio: 'inherit' }).status === 0;

function installPackage({ winget, brew, apt }) {
  if (isWin && works('winget')) {
    return show('winget', ['install', '-e', '--id', winget, '--source', 'winget', '--accept-package-agreements', '--accept-source-agreements']);
  }
  if (isMac && works('brew')) return show('brew', ['install', brew]);
  if (!isWin && !isMac && works('apt-get')) {
    const sudo = process.getuid?.() === 0 ? [] : ['sudo'];
    const [cmd, ...rest] = [...sudo, 'apt-get', 'install', '-y', ...apt];
    return show(cmd, rest);
  }
  return false;
}

export function ensureSystemDeps() {
  const report = [];
  const binPaths = [];

  let python = findPython();
  if (!python) {
    console.log('  -> Chưa có Python >= 3.9, đang cài...');
    installPackage({ winget: 'Python.Python.3.12', brew: 'python3', apt: ['python3', 'python3-pip'] });
    python = findPython();
  }
  report.push(python
    ? ['OK  ', 'Python', python.version]
    : ['FAIL', 'Python', 'chưa cài được. Cài tại https://www.python.org/downloads/ rồi chạy lại bộ cài']);

  const gitDir = isWin ? path.join(process.env.ProgramFiles || 'C:\\Program Files', 'Git', 'cmd') : null;
  const gitReady = () => {
    if (works('git')) return true;
    if (!gitDir || !fs.existsSync(path.join(gitDir, 'git.exe'))) return false;
    binPaths.push(gitDir);
    applyBinPaths([gitDir]);
    return works('git');
  };
  let git = gitReady();
  if (!git) {
    console.log('  -> Chưa có Git, đang cài...');
    installPackage({ winget: 'Git.Git', brew: 'git', apt: ['git'] });
    git = gitReady();
  }
  report.push(git
    ? ['OK  ', 'Git', 'sẵn sàng']
    : ['WARN', 'Git', 'chưa có. Vẫn viết script được, chỉ không tự cập nhật skill từ GitHub']);

  if (python) {
    const py = (args) => spawnSync(python.cmd, [...python.prefix, ...args], { stdio: 'ignore' }).status === 0;
    const ready = py(['-m', 'yt_dlp', '--version']) || (py(['-m', 'pip', 'install', '--quiet', 'yt-dlp']) && py(['-m', 'yt_dlp', '--version']));
    report.push(ready
      ? ['OK  ', 'yt-dlp', 'tải được video mẫu từ link']
      : ['INFO', 'yt-dlp', 'chưa cài được. Clone từ file video vẫn dùng được; từ link thì cài: python -m pip install yt-dlp']);
  }

  for (const [status, name, note] of report) console.log(`  ${status} ${name.padEnd(8)} ${note}`);
  return { python, binPaths };
}
