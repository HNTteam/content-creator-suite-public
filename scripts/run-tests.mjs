#!/usr/bin/env node
/** Chạy bộ kiểm thử bằng đúng bản Python mà bộ Content đang dùng. */
import { spawnSync } from 'node:child_process';
import { findPython, suiteRoot } from './lib/paths.mjs';

const python = findPython();
if (!python) {
  console.error('Không tìm thấy Python 3.9+. Chạy: node install.mjs');
  process.exit(1);
}
const res = spawnSync(python.cmd, [...python.prefix, '-m', 'unittest', 'discover', '-s', 'tests', ...process.argv.slice(2)], {
  stdio: 'inherit',
  cwd: suiteRoot,
  env: { ...process.env, PYTHONUTF8: '1' },
});
process.exit(res.status ?? 1);
