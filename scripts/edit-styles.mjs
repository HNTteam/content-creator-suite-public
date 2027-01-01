#!/usr/bin/env node
/**
 * Phong cách edit mà bộ Edit làm được, hỏi ngay từ bước Content.
 *   npm run -s edit:styles                                  danh mục gọn
 *   npm run -s edit:styles -- "<mô tả>" [--ratio 9:16] [--cast 0|1|2|quay] [--json]
 *   npm run -s edit:styles -- --id <mã> [--json]            luật viết, thứ cần, việc không làm được
 *   npm run -s edit:styles -- --ban-chup ...                dùng bản chụp, không hỏi bộ Edit
 *   npm run -s edit:styles -- --dong-bo                     chép lại bản chụp và hai file dùng chung từ bộ Edit
 * Có bộ Edit trên máy thì mức sẵn sàng là kiểm thật; không có thì dùng bản chụp engine/edit-styles.json.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { findEditSuite, readJson, suiteRoot } from './lib/paths.mjs';
import { LEVELS, matchStyles, parseCast } from './lib/style-match.mjs';

const SNAP = path.join(suiteRoot, 'engine', 'edit-styles.json');
const SHARED = ['style-match.mjs', 'trash.mjs'];
const args = process.argv.slice(2);
const local = args.includes('--ban-chup');
const rest = args.filter((a) => a !== '--ban-chup');
const edit = local ? null : findEditSuite();
const finder = edit && path.join(edit, 'scripts', 'style-find.mjs');
const die = (m, c = 1) => { console.error(m); process.exit(c); };

if (rest.includes('--dong-bo')) {
  if (!finder || !fs.existsSync(finder)) die('Đồng bộ cần bộ Edit bản mới trên máy này.');
  for (const f of SHARED) fs.copyFileSync(path.join(edit, 'scripts', 'lib', f), path.join(suiteRoot, 'scripts', 'lib', f));
  const r = spawnSync(process.execPath, [finder, '--xuat', SNAP], { stdio: 'inherit', cwd: edit });
  process.exit(r.status ?? 1);
}
// Chỉ cho các tùy chọn tra cứu đi qua: ghi vào dự án Edit là việc của bộ Edit.
const allowed = new Set(['--json', '--id', '--ratio', '--cast']);
const bad = rest.find((a) => a.startsWith('--') && !allowed.has(a));
if (bad) die(`Không có tùy chọn ${bad}`);

if (finder && fs.existsSync(finder)) {
  const r = spawnSync(process.execPath, [finder, ...rest], { encoding: 'utf8', cwd: edit, maxBuffer: 16 * 1024 * 1024 });
  // Lệnh gợi ý của bộ Edit đổi sang cách gọi từ thư mục này.
  process.stdout.write((r.stdout || '').replaceAll('npm run skills:hunt', 'npm run edit -- skills:hunt').replaceAll('npm run -s style:find', 'npm run -s edit:styles')); process.stderr.write(r.stderr || '');
  process.exit(r.status ?? 1);
}

const opt = {}; const text = [];
for (let i = 0; i < rest.length; i += 1) {
  if (rest[i] === '--json') opt.json = true;
  else if (rest[i].startsWith('--')) { const v = rest[i + 1]; if (!v || v.startsWith('--')) die(`Thiếu giá trị sau ${rest[i]}`); opt[rest[i].slice(2)] = v; i += 1; } else text.push(rest[i]);
}
const snap = readJson(SNAP, null);
if (!snap?.styles?.length) die('Thiếu engine/edit-styles.json. Chạy: npm run update');
const note = `Theo bản chụp ngày ${snap.snapshotDate}, chưa kiểm trên máy.`;
const line = (s) => `${s.id} · ${s.label} · ${s.ratios.join('/') || 'theo mẫu'} · hướng ${s.track}`;
const show = (s) => {
  console.log(`${s.label} (${s.id})\n  Mức: ${s.level}\n  Hướng: ${s.track} · Khung: ${s.ratios.join(', ') || 'theo mẫu'}`);
  for (const [name, v] of [['Hợp với', s.bestFor], ['Cần đưa vào', s.inputs.join('; ')], ['Luật viết', s.scriptRules.join('; ')], ['Không làm được', s.cannot.join('; ')]]) if (v) console.log(`  ${name}: ${v}`);
};
const query = text.join(' ').trim();
try {
  if (opt.id) {
    const s = snap.styles.find((x) => x.id === opt.id || x.styleId === opt.id);
    if (opt.json) console.log(JSON.stringify(s || { level: LEVELS.none, id: opt.id }, null, 2));
    else if (s) show(s); else console.log(`${LEVELS.none}: danh mục không có mã "${opt.id}".`);
    if (!s) process.exitCode = 3;
  } else if (!query) {
    if (opt.json) console.log(JSON.stringify(snap, null, 2)); else console.log([...snap.styles.map(line), note].join('\n'));
  } else {
    const r = matchStyles(query, snap.styles, { cast: parseCast(opt.cast), ratio: opt.ratio || null });
    const get = (id) => snap.styles.find((s) => s.id === id);
    const near = r.results.filter((x) => x.id !== r.match && x.score > 0.1).slice(0, 2);
    const style = r.match ? get(r.match) : null;
    if (opt.json) console.log(JSON.stringify({ query, level: style?.level || LEVELS.none, style, score: style ? r.results[0].score : 0, notes: style ? r.results[0].notes : [], missingWords: r.missing, near: near.map((x) => ({ ...x, label: get(x.id).label })) }, null, 2));
    else {
      if (style) show(style); else console.log(`${LEVELS.none} trong bộ Edit.`);
      if (near.length) console.log(`  Gần nhất: ${near.map((x) => `${get(x.id).label} (${x.id})`).join(' | ')}`);
      console.log(`  ${note}`);
    }
  }
} catch (e) { die(`Lỗi: ${e.message}`); }
