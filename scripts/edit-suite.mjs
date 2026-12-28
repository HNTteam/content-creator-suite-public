#!/usr/bin/env node
/**
 * Gọi lệnh của bộ Edit mà không cần biết nó nằm ở đâu.
 *
 *   npm run edit                                             In vị trí bộ Edit đang dùng
 *   npm run edit -- pipe:new --name <du-an> --track <huong>  Chạy lệnh npm của bộ Edit
 */
import { spawnSync } from 'node:child_process';
import { findEditSuite } from './lib/paths.mjs';

const suite = findEditSuite();
if (!suite) {
  console.error('Chưa tìm thấy bộ Edit (video-skills-suite). Đặt nó gần thư mục Content Creator, hoặc chạy: node install.mjs --video-suite "<đường dẫn>"');
  process.exit(1);
}

const [command, ...args] = process.argv.slice(2);
if (!command) {
  console.log(suite);
  process.exit(0);
}
if (!process.env.npm_execpath) {
  console.error('Hãy gọi bằng: npm run edit -- <lệnh> [tham số]');
  process.exit(1);
}
const res = spawnSync(process.execPath, [process.env.npm_execpath, '--prefix', suite, 'run', command, '--', ...args], { stdio: 'inherit', cwd: suite });
process.exit(res.status ?? 1);
