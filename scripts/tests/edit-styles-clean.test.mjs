import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { findEditSuite, readJson, suiteRoot } from '../lib/paths.mjs';
import { listItems } from '../clean.mjs';

const ask = (...a) => spawnSync(process.execPath, ['scripts/edit-styles.mjs', '--ban-chup', ...a], { cwd: suiteRoot, encoding: 'utf8' });

test('Bản chụp: đủ trường, tìm đúng, chất liệu lạ thì chưa có', () => {
  const snap = readJson(path.join(suiteRoot, 'engine/edit-styles.json'));
  assert.match(snap.snapshotDate, /^\d{4}-\d\d-\d\d$/);
  for (const s of snap.styles) { assert.ok(s.id && s.label && s.track && Array.isArray(s.ratios) && Array.isArray(s.cannot)); assert.equal(s.level, 'CHƯA KIỂM TRÊN MÁY'); }
  assert.equal(JSON.parse(ask('biểu đồ nến phân tích kỹ thuật', '--json').stdout).style.track, 'trading-chart');
  const r = JSON.parse(ask('hoạt hình màu nước', '--json').stdout); assert.equal(r.level, 'CHƯA CÓ'); assert.equal(r.style, null);
  assert.equal(ask('--id', 'khong-co', '--json').status, 3); assert.equal(ask('--xuat', 'x').status, 1);
});

test('File dùng chung giống hệt bản của bộ Edit trên máy', (t) => {
  const edit = findEditSuite();
  if (!edit || !fs.existsSync(path.join(edit, 'scripts/lib/style-match.mjs'))) { t.skip('máy không có bộ Edit bản mới'); return; }
  const text = (f) => fs.readFileSync(f, 'utf8').replaceAll('\r\n', '\n');
  for (const f of ['style-match.mjs', 'trash.mjs']) assert.equal(text(path.join(suiteRoot, 'scripts/lib', f)), text(path.join(edit, 'scripts/lib', f)), `${f}: chạy npm run edit:styles -- --dong-bo`);
});

test('Dọn nháp: chỉ chọn nháp, nghe thử, bộ nhớ đệm đã cũ', (t) => {
  const ws = fs.mkdtempSync(path.join(os.tmpdir(), 'content dọn ')); t.after(() => fs.rmSync(ws, { recursive: true, force: true }));
  const old = new Date(Date.now() - 8 * 86400000);
  const put = (f, aged = true, v = '{}') => { const p = path.join(ws, f); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, v); if (aged) fs.utimesSync(p, old, old); };
  for (const f of ['_nhap/a.json', 'projects/E01/nghe-thu/a.mp3', 'cache/a.json', 'projects/E01/state.json', 'projects/E01/revisions/script/v001.json', 'projects/E01/exports/script-v001/script.md', 'projects/E01/samples/M01.json', 'projects/E01/goi-dang.md', 'LESSONS.md', '_luu-tru/2026-12/x.md']) put(f);
  put('_nhap/moi.json', false); put('cache/con-han.json', false, '{"expired":1}'); put('cache/het-han.json', false, '{"expires":"2020-01-01T00:00:00Z"}');
  assert.deepEqual(listItems(ws).map((i) => path.relative(ws, i.file).split(path.sep).join('/')).sort(), ['_nhap/a.json', 'cache/a.json', 'cache/het-han.json', 'projects/E01/nghe-thu/a.mp3']);
});
