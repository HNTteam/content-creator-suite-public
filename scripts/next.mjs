#!/usr/bin/env node
/**
 * BƯỚC KẾ TIẾP: in đúng phần việc của cổng đang đứng, để agent khỏi đọc lại cả bộ tài liệu.
 *   npm run -s next              → bước khởi động + danh sách tập
 *   npm run -s next -- <ID>      → cổng đang dở, luật và file cần đọc
 *   thêm --gon  → bỏ luật cứng (đã đọc trong phiên này) · thêm --buoc 0..5 → xem bước khác
 * Chỉ đọc. Không ghi trạng thái, không duyệt thay.
 */
import fs from 'node:fs';
import path from 'node:path';
import { suiteRoot, readJson } from './lib/paths.mjs';

const REF = '00-orchestrator/ice-guided-workflow/references';
const read = (f) => fs.readFileSync(path.join(suiteRoot, f), 'utf8').replace(/^\uFEFF/, '').replaceAll('\r\n', '\n');

/** Cắt khối ```text của Mục A thành từng bước. MASTER_PROMPT_VI.md là nguồn duy nhất. */
export function sections(md) {
  const body = md.slice(md.indexOf('\n## A.')).match(/```text\n([\s\S]*?)\n```/)?.[1] || '';
  const heads = [...body.matchAll(/^(BƯỚC (\d)|LUẬT CỨNG)[^\n]*$/gm)];
  const out = { uutien: body.match(/^THỨ TỰ ƯU TIÊN KHI VIẾT[^\n]*/m)?.[0] || '' };
  heads.forEach((h, i) => { out[h[2] ?? 'luat'] = body.slice(h.index, heads[i + 1]?.index ?? body.length).trim(); });
  return out;
}

/** Cổng đang đứng: chỉ tính lời duyệt đúng bản đang dùng. */
export function stepOf(state) {
  const ok = (g) => { const a = state.approvals?.[g], b = state.active?.[g]; return Boolean(a && b && a.sha256 === b.sha256); };
  if (!ok('topic')) return 1;
  if (!ok('direction')) return 2;
  return ok('script') ? 4 : 3;
}

/** Bản riêng trong private/ đứng trước bản trong kho. */
export function resolveRef(file, root = suiteRoot) {
  const own = path.posix.join('private', file);
  return [own, file].find((f) => fs.existsSync(path.join(root, f))) || null;
}

const skill = (dir) => `${dir}/SKILL.md`;
const FILES = {
  0: [skill('00-orchestrator/content-pipeline-router'), `${REF}/vibes.md`],
  1: [`${REF}/dna.md`, `${REF}/clarity.md`],
  2: [skill('01-research-and-strategy/ice-deep-research'), skill('02-hooks-and-creative/ice-creative-direction'), `${REF}/storycraft.md`],
  3: [skill('03-vietnamese-writing-humanize/ice-human-writing'), skill('04-spoken-and-production-script/ice-production-script'),
    skill('05-qa-and-editorial-memory/ice-editorial-qa'), `${REF}/natural.md`, `${REF}/clarity.md`, `${REF}/humor.md`, `${REF}/emotion.md`],
  4: [],
  5: [],
};

function main() {
  const args = process.argv.slice(2);
  const i = args.indexOf('--buoc');
  const forced = i >= 0 ? args[i + 1] : null;
  const id = args.find((a, k) => !a.startsWith('--') && (i < 0 || k !== i + 1));
  const parts = sections(read('MASTER_PROMPT_VI.md'));
  if (!parts[0] || !parts.luat) throw Error('Không đọc được Mục A trong MASTER_PROMPT_VI.md.');
  const base = path.join(suiteRoot, 'ice-workspace', 'projects');
  const out = [];
  let step = 0;
  if (!id) {
    const list = (fs.existsSync(base) ? fs.readdirSync(base) : []).map((n) => readJson(path.join(base, n, 'state.json'), null)).filter(Boolean)
      .sort((a, b) => String(b.updated).localeCompare(String(a.updated))).slice(0, 6);
    if (list.length) out.push(`TẬP GẦN ĐÂY\n${list.map((s) => `- ${s.id} · ${['', 'đang G1', 'đang G2', 'đang G3', 'đã duyệt G3'][stepOf(s)]} · ${String(s.updated).slice(0, 10)}`).join('\n')}`);
  } else {
    if (path.basename(id) !== id) throw Error('Mã tập không hợp lệ.');
    const state = readJson(path.join(base, id, 'state.json'), null);
    if (!state) throw Error(`Chưa có tập "${id}". Chạy: npm run -s next`);
    step = stepOf(state);
    const topic = state.active?.topic?.revision;
    const saved = topic ? readJson(path.join(base, id, 'revisions', 'topic', `v${String(topic).padStart(3, '0')}.json`), {}) : {};
    const vibe = JSON.stringify(saved).match(/VB(0[1-9]|1[0-2])/)?.[0] || 'VBxx';
    const gate = ['', 'topic', 'direction', 'script'][step];
    const flag = state.profile && state.profile !== 'cung-va-cau' ? ` --profile ${state.profile}` : '';
    out.push(`TẬP ${id} · hồ sơ ${state.profile || 'mặc định'} · vibe ${vibe}${gate ? `\nBài học của cổng này: npm run -s ice -- learn-context --stage ${gate} --vibe ${vibe}${flag}` : ''}`);
  }
  const want = forced ?? String(step);
  if (!/^[0-5]$/.test(want)) throw Error('--buoc nhận số 0 đến 5.');
  if (want === '3' && !args.includes('--gon')) out.push(parts.uutien);
  out.push(parts[want]);
  if (!args.includes('--gon')) out.push(parts.luat);
  const files = FILES[want].map((f) => resolveRef(f)).filter(Boolean);
  out.push(`CẦN ĐỌC Ở BƯỚC NÀY (đã tính bản riêng trong private/; file nào đã đọc trong phiên thì thôi)\n${files.map((f) => `- ${f} (${(fs.statSync(path.join(suiteRoot, f)).size / 1024).toFixed(0)} KB)`).join('\n') || '- Không có.'}`);
  if (want === '1') out.push('Săn tin 48h đọc thêm hai skill `ice-auto-research-radar`, `ice-trend-radar`. Tra từ khóa: `topic-keywords`. Clone video mẫu đọc thêm `clone-video.md`.');
  out.push('Qua cổng thì chạy lại lệnh này với --gon để nhận bước sau. Không cần đọc cả MASTER_PROMPT_VI.md hay SYSTEM_GUIDE_VI.md.');
  console.log(out.join('\n\n'));
}

if (process.argv[1] && path.basename(process.argv[1]) === 'next.mjs') {
  try { main(); } catch (e) { console.error(e.message); process.exitCode = 1; }
}
