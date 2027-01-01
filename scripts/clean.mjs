#!/usr/bin/env node
/**
 * Dọn file nháp của bộ Content. Mặc định CHỈ LIỆT KÊ. Không đụng revisions, exports, mẫu, state, private.
 *   npm run clean                       liệt kê
 *   npm run clean -- --apply            chuyển vào _thung-cho/<ngày>/ cạnh bộ Content (chưa xóa)
 *   npm run clean -- --khoi-phuc <ngày> trả về chỗ cũ
 *   Xem và xóa lô quá 30 ngày: npm run edit -- clean --thung-cho | --xoa-han (hai bộ nằm cạnh nhau dùng chung thùng chờ)
 */
import fs from 'node:fs';
import path from 'node:path';
import { suiteRoot } from './lib/paths.mjs';
import { human, moveToTrash, restore, walk } from './lib/trash.mjs';

const KEEP = 7 * 86400000;
export const GROUPS = { nhap: 'Bản nháp đã quá 7 ngày', 'nghe-thu': 'File nghe thử đã quá 7 ngày', cache: 'Kết quả tra cứu đã quá 7 ngày hoặc hết hạn' };

export function listItems(workspace, now = Date.now()) {
  const old = (f) => now - fs.statSync(f).mtimeMs > KEEP;
  const out = [];
  const add = (files, group, redo) => { for (const f of files) out.push({ file: f, group, redo, size: fs.statSync(f).size }); };
  add(walk(path.join(workspace, '_nhap')).filter(old), 'nhap', 'Bản đã nộp vẫn nằm trong revisions');
  const base = path.join(workspace, 'projects');
  for (const n of fs.existsSync(base) ? fs.readdirSync(base) : []) add(walk(path.join(base, n, 'nghe-thu')).filter(old), 'nghe-thu', `npm run vo:preview -- ${n}`);
  const expired = (f) => { try { return new Date(JSON.parse(fs.readFileSync(f, 'utf8')).expires).getTime() < now; } catch { return false; } };
  add(walk(path.join(workspace, 'cache')).filter((f) => old(f) || expired(f)), 'cache', 'Tra lại khi cần');
  add(walk(path.join(workspace, 'keywords')).filter(old), 'cache', 'npm run topic:keywords -- "<chủ đề>"');
  return out;
}

function main() {
  const args = process.argv.slice(2);
  const home = path.resolve(suiteRoot, '..');
  const workspace = path.join(suiteRoot, 'ice-workspace');
  const k = args.indexOf('--khoi-phuc');
  if (k >= 0) { const r = restore(home, args[k + 1]); console.log(`Đã trả ${r.files} file (${human(r.bytes)}) về chỗ cũ.`); return; }
  const bad = args.find((a) => a !== '--apply');
  if (bad) throw new Error(`Không có tùy chọn ${bad}`);
  const items = listItems(workspace);
  for (const [g, label] of Object.entries(GROUPS)) {
    const mine = items.filter((i) => i.group === g);
    if (!mine.length) continue;
    console.log(`\n${label}: ${human(mine.reduce((s, i) => s + i.size, 0))}, ${mine.length} file`);
    for (const i of mine.slice(0, 10)) console.log(`  ${path.relative(workspace, i.file).split(path.sep).join('/')} · ${human(i.size)}`);
    if (mine.length > 10) console.log(`  và ${mine.length - 10} file nữa`);
  }
  if (!items.length) { console.log('Không có gì để dọn.'); return; }
  if (!args.includes('--apply')) { console.log('\nChưa dọn gì. Muốn chuyển vào thùng chờ (lấy lại được): npm run clean -- --apply'); return; }
  const r = moveToTrash(home, [workspace], items);
  console.log(`Đã chuyển ${r.files} file (${human(r.bytes)}) vào ${r.dir}\nLấy lại: npm run clean -- --khoi-phuc ${r.batch}`);
}
if (process.argv[1] && path.basename(process.argv[1]) === 'clean.mjs') { try { main(); } catch (e) { console.error(`Lỗi: ${e.message}`); process.exitCode = 1; } }
