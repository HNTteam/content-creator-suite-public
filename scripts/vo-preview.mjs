#!/usr/bin/env node
/**
 * Nghe thử 1–3 đoạn đầu trước khi duyệt G3, đọc bằng lệnh giọng có sẵn của bộ Edit.
 *
 *   npm run vo:preview -- <ID>                 đoạn đầu của script đang nộp (chưa có script: câu đọc thử của hướng kể)
 *   npm run vo:preview -- <ID> --doan 2        đọc 2 đoạn đầu (tối đa 3)
 *   npm run vo:preview -- <ID> --file <json>   đọc từ bản nháp script-vo chưa nộp
 *   Thêm: --config <voice.json> (giọng riêng) · --ca-nhan (cho tự chọn bộ đọc, chỉ tập cá nhân của kênh)
 *
 * File nằm ở ice-workspace/projects/<ID>/nghe-thu/. Chỉ để nghe: không phải giọng đã duyệt, không đổi trạng thái cổng.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { findEditSuite, readJson, suiteRoot } from './lib/paths.mjs';

/** Giọng có sẵn của VieNeu, dùng được cho mọi mục đích. Đổi bằng private/nghe-thu-voice.json hoặc --config. */
export const DEFAULT_VOICES = { cau: { preset: 'Hải Đăng' }, cung: { preset: 'Xuân Vĩnh' }, narrator: { preset: 'Xuân Vĩnh' } };
const key = (s) => String(s || 'narrator').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/gi, 'd').toLowerCase().replace(/[^a-z0-9]+/g, '-');
const SPEAKER = /^\s*(CAU|CUNG|CẦU|NARRATOR)\s*:\s*/i;

/** Lời → các dòng "giọng: câu" mà lệnh voice đọc được. */
export function toLines(text, speaker) {
  let who = key(speaker);
  return String(text).split(/\r?\n/).map((l) => l.trim()).filter(Boolean).map((l) => {
    const m = l.match(SPEAKER);
    if (m) who = key(m[1]);
    return [who, l.replace(SPEAKER, '').trim()];
  }).filter(([, t]) => t);
}

/** Lấy lời cần nghe từ script, hoặc câu đọc thử của hướng kể khi chưa có script. */
export function pick(script, direction, count = 1, angleId = null) {
  const seg = (script?.segments || []).filter((s) => s.voice_text || s.text).slice(0, count);
  if (seg.length) return { tu: `script, ${seg.length} đoạn đầu`, lines: seg.flatMap((s) => toLines(s.voice_text || s.text, s.speaker)) };
  const angles = direction?.angles || [];
  const angle = angles.find((a) => a.id === (angleId || direction?.recommended)) || angles[0];
  const text = [angle?.vo_sample || angle?.hook || ''].flat().join('\n').trim();
  return text ? { tu: `hướng kể ${angle.id}`, lines: toLines(text, 'narrator') } : null;
}

export function voiceConfig(base, lines, personal) {
  const voices = { ...DEFAULT_VOICES, ...(base?.voices || {}) };
  const used = [...new Set(lines.map(([w]) => w))];
  const fallback = voices[key(base?.macDinh)] || voices.narrator;
  return { vung: 'bac', ...base, macDinh: used[0], ...(personal ? {} : { engine: 'vieneu' }),
    voices: Object.fromEntries(used.map((w) => { const v = { ...(voices[w] || fallback) }; if (!personal) delete v.engine; return [w, v]; })) };
}

function main() {
  const argv = process.argv.slice(2);
  const val = (f) => { const i = argv.indexOf(f); return i >= 0 ? argv[i + 1] : null; };
  const id = argv[0];
  if (!id || id.startsWith('--') || path.basename(id) !== id) throw Error('Dùng: npm run vo:preview -- <ID> [--doan 1..3]');
  const count = Number(val('--doan') || 1);
  if (![1, 2, 3].includes(count)) throw Error('--doan nhận 1, 2 hoặc 3.');
  const dir = path.join(suiteRoot, 'ice-workspace', 'projects', id);
  const state = readJson(path.join(dir, 'state.json'), null);
  if (!state) throw Error(`Chưa có tập "${id}".`);
  const personal = argv.includes('--ca-nhan');
  if (personal && state.profile !== 'cung-va-cau') throw Error('--ca-nhan chỉ dùng cho tập cá nhân của kênh. Tập này đọc thử bằng VieNeu, bỏ cờ đó.');
  const rev = (s) => { const n = state.active?.[s]?.revision; return n ? readJson(path.join(dir, 'revisions', s, `v${String(n).padStart(3, '0')}.json`), null) : null; };
  const draft = val('--file') ? readJson(path.resolve(val('--file')), null) : null;
  if (val('--file') && !draft) throw Error('Không đọc được file ở --file.');
  const got = pick(draft || rev('script'), rev('direction'), count, state.approvals?.direction?.selection);
  if (!got) throw Error('Tập chưa có lời để đọc thử.');

  const suite = findEditSuite();
  if (!suite) { console.log('Chưa có bộ Edit nên chưa đọc thử được. Bỏ qua bước này, duyệt G3 bằng bản chữ như bình thường.'); return; }
  const own = path.join(suiteRoot, 'private', 'nghe-thu-voice.json');
  const cfgFile = val('--config') ? path.resolve(val('--config')) : fs.existsSync(own) ? own : null;
  const base = cfgFile ? readJson(cfgFile, null) : {};
  if (!base) throw Error(`Không đọc được cấu hình giọng: ${cfgFile}`);

  const out = path.join(dir, 'nghe-thu');
  fs.mkdirSync(out, { recursive: true });
  const script = path.join(out, 'loi.txt'), config = path.join(out, 'voice.json'), wav = path.join(out, 'nghe-thu.wav');
  fs.writeFileSync(script, `${got.lines.map(([w, t]) => `${w}: ${t}`).join('\n')}\n`, 'utf8');
  fs.writeFileSync(config, `${JSON.stringify(voiceConfig(base, got.lines, personal), null, 2)}\n`, 'utf8');
  if (!process.env.npm_execpath) throw Error('Hãy gọi bằng: npm run vo:preview -- <ID>');
  const r = spawnSync(process.execPath, [process.env.npm_execpath, '--prefix', suite, 'run', '-s', 'voice', '--', 'run', '--script', script, '--config', config, '--out', wav, '--work', path.join(out, '.tam')], { stdio: 'inherit', cwd: suite });
  if (r.status !== 0 || !fs.existsSync(wav)) throw Error('Chưa đọc thử được (xem lỗi ở trên). Việc duyệt G3 không phụ thuộc bước này.');
  console.log(`\nNghe thử (${got.tu}): ${wav}\nChỉ để nghe nhịp và cảm xúc. Giọng chính thức vẫn làm và duyệt ở bộ Edit.`);
}

if (process.argv[1] && path.basename(process.argv[1]) === 'vo-preview.mjs') {
  try { main(); } catch (e) { console.error(`[vo:preview] ${e.message}`); process.exitCode = 1; }
}
