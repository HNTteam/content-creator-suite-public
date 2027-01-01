#!/usr/bin/env node
/**
 * Người xem đang gõ gì về chủ đề này? Lấy gợi ý tìm kiếm tiếng Việt của YouTube và Google, gom theo ý định.
 *
 *   npm run -s topic:keywords -- "<chủ đề>"
 *   Thêm: --lam-moi (bỏ bản lưu 24 giờ) · --json (in dữ liệu đầy đủ)
 *
 * Miễn phí, không cần khóa. Chỉ gửi cụm chủ đề. Đây là gợi ý tìm kiếm, KHÔNG có số lượt tìm.
 * Nguồn gợi ý không phải API chính thức: bị chặn thì báo và thoát êm, tập vẫn làm tiếp được.
 * Cách làm phỏng theo skill keyword-research, keyword-clustering của every-app/open-seo (MIT), viết lại cho video.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { suiteRoot, readJson } from './lib/paths.mjs';

export const MAX_CALLS = 15;
const DAY = 24 * 3600 * 1000;
const PAUSE_MS = 350;
export const clean = (s) => String(s).normalize('NFC').toLowerCase().replace(/[?!.,;:"“”]+/g, ' ').replace(/\s+/g, ' ').trim();
const has = (q, words) => words.some((w) => ` ${q} `.includes(` ${w} `));

const INTENTS = [
  ['so-sanh', 'Muốn so sánh', ['so với', 'so sánh', 'khác gì', 'khác nhau', 'khác với', 'hay là', 'vs', 'hơn', 'tốt nhất']],
  ['tin-nong', 'Tin nóng', ['hôm nay', 'hôm qua', 'ngày mai', 'tối nay', 'sáng nay', 'chiều nay', 'tuần này', 'tháng này', 'năm nay', 'mới nhất', 'trực tiếp', 'tin tức', 'dự báo', 'bao giờ', 'khi nào']],
  ['muon-lam', 'Muốn làm', ['cách', 'hướng dẫn', 'có nên', 'nên', 'làm sao để', 'mua', 'bán', 'đầu tư', 'học', 'app', 'tính']],
  ['muon-hieu', 'Muốn hiểu', ['là gì', 'là sao', 'vì sao', 'tại sao', 'sao', 'thế nào', 'như thế nào', 'nghĩa là', 'nguyên nhân', 'ảnh hưởng', 'tác động', 'ví dụ', 'giải thích', 'lịch sử', 'ai', 'do đâu']],
];
const QUESTION = ['gì', 'sao', 'vì sao', 'tại sao', 'thế nào', 'bao nhiêu', 'bao giờ', 'khi nào', 'ở đâu', 'do đâu', 'có nên', 'ai', 'bao lâu', 'mấy'];

export function classify(query) {
  const q = clean(query);
  const hit = INTENTS.find(([, , words]) => has(q, words)) || (/\b20\d\d\b/.test(q) ? INTENTS[1] : null);
  return { yDinh: hit ? hit[0] : 'khac', cauHoi: has(q, QUESTION) || /\skhông$/.test(q) };
}

/** Phần lõi của chủ đề, bỏ đuôi và đầu câu hỏi để mở rộng không bị lặp. */
export const coreOf = (topic) => clean(topic).replace(/^(vì sao|tại sao|cách)\s+/, '').replace(/\s+(là gì|là sao|thế nào|như thế nào)$/, '') || clean(topic);

/** Danh sách lượt gọi: chủ đề gốc, câu hỏi thường gặp, rồi vài gợi ý đầu (một tầng). */
export function plan(topic, firstSuggestions = []) {
  const t = clean(topic), core = coreOf(topic);
  const list = [['yt', t], ['web', t], ['yt', `${core} là gì`], ['yt', `vì sao ${core}`], ['web', `tại sao ${core}`], ['yt', `${core} ảnh hưởng`],
    ['yt', `cách ${core}`], ['yt', `có nên ${core}`], ['yt', `${core} so với`], ...firstSuggestions.slice(0, 6).map((q) => ['yt', clean(q)])];
  const seen = new Set();
  return list.filter(([s, q]) => !seen.has(`${s}|${q}`) && seen.add(`${s}|${q}`)).slice(0, MAX_CALLS);
}

/** Gộp trùng, bỏ gợi ý lạc đề, giữ thứ tự xuất hiện. */
export function collect(topic, results) {
  const words = coreOf(topic).split(' ').filter((w) => w.length > 1);
  const need = words.length <= 3 ? words.length : Math.ceil(words.length * 0.6);
  const map = new Map();
  for (const { nguon, goiY } of results) for (const raw of goiY) {
    const q = clean(raw);
    if (!q || words.filter((w) => ` ${q} `.includes(` ${w} `)).length < need) continue;
    const it = map.get(q) || { tuKhoa: q, ...classify(q), nguon: [], lanGap: 0 };
    it.lanGap += 1;
    if (!it.nguon.includes(nguon)) it.nguon.push(nguon);
    map.set(q, it);
  }
  return [...map.values()];
}

export async function suggest(source, q, fetcher = fetch) {
  const url = new URL('https://suggestqueries.google.com/complete/search');
  for (const [k, v] of Object.entries({ client: 'firefox', hl: 'vi', gl: 'VN', q, ...(source === 'yt' ? { ds: 'yt' } : {}) })) url.searchParams.set(k, v);
  const res = await fetcher(url, { signal: AbortSignal.timeout(12000) });
  if (!res.ok) throw Error(`HTTP ${res.status}`);
  const charset = res.headers.get('content-type')?.match(/charset=([\w-]+)/i)?.[1] || 'utf-8';
  const data = JSON.parse(new TextDecoder(charset).decode(await res.arrayBuffer()));
  return Array.isArray(data?.[1]) ? data[1].filter((x) => typeof x === 'string') : [];
}

/** Gọi lần lượt, có nghỉ. Hai lỗi liền nhau thì dừng và giữ phần đã có. */
export async function gather(topic, { fetcher = fetch, pause = PAUSE_MS } = {}) {
  const results = [], errors = [];
  let queue = plan(topic), calls = 0, streak = 0;
  for (let i = 0; i < queue.length && calls < MAX_CALLS && streak < 2; i += 1) {
    if (calls) await new Promise((r) => setTimeout(r, pause));
    const [nguon, q] = queue[i];
    calls += 1;
    try {
      const goiY = await suggest(nguon, q, fetcher);
      results.push({ nguon, hoi: q, goiY });
      streak = 0;
      if (i === 0) { // mở rộng từ gợi ý bền trước, tin trong ngày để sau
        const more = goiY.filter((s) => clean(s) !== clean(topic)), hot = (s) => classify(s).yDinh === 'tin-nong';
        queue = plan(topic, [...more.filter((s) => !hot(s)), ...more.filter(hot)]);
      }
    } catch (e) { errors.push(`${q}: ${e.message}`); streak += 1; }
  }
  return { results, errors, calls };
}

export function render(d) {
  const line = (k) => `- ${k.tuKhoa}${k.cauHoi ? ' (câu hỏi)' : ''}${k.lanGap > 1 ? ` · gặp ${k.lanGap} lần` : ''}`;
  const out = [`NGƯỜI XEM ĐANG GÕ GÌ: ${d.chuDe}`, 'Gợi ý tìm kiếm của YouTube và Google, không có số lượt tìm. "Gặp nhiều lần" chỉ là số lượt gợi ý lặp lại.'];
  for (const [id, label] of [['muon-hieu', 'Muốn hiểu'], ['so-sanh', 'Muốn so sánh'], ['muon-lam', 'Muốn làm'], ['tin-nong', 'Tin nóng'], ['khac', 'Khác']]) {
    const list = d.tuKhoa.filter((k) => k.yDinh === id).sort((a, b) => b.cauHoi - a.cauHoi || b.lanGap - a.lanGap);
    if (list.length) out.push(`${label} (${list.length})\n${list.slice(0, 10).map(line).join('\n')}`);
  }
  return out.join('\n\n');
}

async function main() {
  const argv = process.argv.slice(2);
  const topic = argv.filter((a) => !a.startsWith('--')).join(' ').trim();
  if (!topic || topic.length > 80) { console.error('Dùng: npm run -s topic:keywords -- "<chủ đề ngắn, tối đa 80 ký tự>"'); process.exitCode = 1; return; }
  const dir = path.join(suiteRoot, 'ice-workspace', 'keywords');
  const file = path.join(dir, `${createHash('sha256').update(clean(topic)).digest('hex').slice(0, 16)}.json`);
  let d = argv.includes('--lam-moi') ? null : readJson(file, null);
  if (!d?.luc || Date.now() - Date.parse(d.luc) > DAY) {
    const { results, errors, calls } = await gather(topic);
    if (!results.length) { console.log(`Chưa lấy được gợi ý tìm kiếm (${errors[0] || 'không rõ'}). Bỏ qua bước này, làm tiếp bằng nguồn khác; đừng tự đoán từ khóa.`); return; }
    d = { chuDe: clean(topic), luc: new Date().toISOString(), ghiChu: 'Gợi ý tìm kiếm, không có số lượt tìm', soLuotGoi: calls, loi: errors, tuKhoa: collect(topic, results) };
    if (!errors.length) { fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(file, `${JSON.stringify(d, null, 2)}\n`, 'utf8'); }
  }
  console.log(argv.includes('--json') ? JSON.stringify(d, null, 2) : render(d));
  if (d.loi?.length) console.log(`\nThiếu ${d.loi.length} lượt do nguồn không trả lời.`);
}

if (process.argv[1] && path.basename(process.argv[1]) === 'topic-keywords.mjs') main().catch((e) => { console.error(e.message); process.exitCode = 1; });
