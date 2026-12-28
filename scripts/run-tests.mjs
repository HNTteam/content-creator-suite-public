#!/usr/bin/env node
/** Chạy bộ kiểm thử bằng đúng bản Python mà bộ Content đang dùng; các file test chạy song song. */
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { findPython, suiteRoot } from './lib/paths.mjs';

const python = findPython();
if (!python) {
  console.error('Không tìm thấy Python 3.9+. Chạy: node install.mjs');
  process.exit(1);
}
const extra = process.argv.slice(2);
const files = fs.readdirSync(path.join(suiteRoot, 'tests')).filter((f) => /^test_.*\.py$/.test(f));
let total = 0;
const codes = await Promise.all(files.map((file) => new Promise((done) => {
  const p = spawn(python.cmd, [...python.prefix, '-m', 'unittest', 'discover', '-s', 'tests', '-p', file, ...extra], { cwd: suiteRoot, env: { ...process.env, PYTHONUTF8: '1' } });
  let out = '';
  p.stdout.on('data', (d) => { out += d; });
  p.stderr.on('data', (d) => { out += d; });
  p.on('close', (code) => {
    const n = Number(out.match(/^Ran (\d+) test/m)?.[1] || 0);
    total += n;
    console.log(`${code === 0 && n ? 'OK  ' : 'FAIL'} ${file} (${n} test)`);
    if (code !== 0 || !n) console.log(out);
    done(code === 0 && n ? 0 : 1);
  });
})));
const bad = codes.filter(Boolean).length;
console.log(bad ? `\nLỖI ở ${bad}/${files.length} file test.` : `\nĐẠT ${total} test.`);
process.exit(bad ? 1 : 0);
