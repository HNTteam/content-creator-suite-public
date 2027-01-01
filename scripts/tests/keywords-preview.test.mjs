import test from 'node:test';
import assert from 'node:assert/strict';
import { MAX_CALLS, classify, collect, coreOf, gather, plan } from '../topic-keywords.mjs';
import { pick, toLines, voiceConfig } from '../vo-preview.mjs';

const reply = (list) => ({ ok: true, headers: new Headers({ 'content-type': 'text/javascript; charset=UTF-8' }), arrayBuffer: async () => new TextEncoder().encode(JSON.stringify(['q', list])).buffer });

test('Gom đúng ý định và nhận ra câu hỏi', () => {
  assert.deepEqual(classify('Lạm phát là gì?'), { yDinh: 'muon-hieu', cauHoi: true });
  assert.deepEqual(classify('giá vàng hôm nay'), { yDinh: 'tin-nong', cauHoi: false });
  assert.equal(classify('cách tính lạm phát').yDinh, 'muon-lam');
  assert.equal(classify('vàng khác gì bạc').yDinh, 'so-sanh');
  assert.equal(classify('giá cà phê 2027').yDinh, 'tin-nong');
  assert.equal(classify('giá cà phê').yDinh, 'khac');
});

test('Mở rộng một tầng, không trùng, không quá giới hạn', () => {
  assert.equal(coreOf('Vì sao lạm phát'), 'lạm phát');
  const p = plan('lạm phát là gì', Array.from({ length: 20 }, (_, i) => `lạm phát ${i}`));
  assert.ok(p.length <= MAX_CALLS);
  assert.equal(new Set(p.map((x) => x.join('|'))).size, p.length);
});

test('Gộp từ trùng và bỏ gợi ý lạc đề', () => {
  const r = collect('giá vàng', [{ nguon: 'yt', goiY: ['Giá vàng SJC', 'lính giáo vàng'] }, { nguon: 'web', goiY: ['giá vàng sjc'] }]);
  assert.deepEqual(r.map((x) => [x.tuKhoa, x.lanGap, x.nguon]), [['giá vàng sjc', 2, ['yt', 'web']]]);
});

test('Bị chặn thì dừng sau hai lỗi liền nhau, không ném lỗi', async () => {
  let n = 0;
  const g = await gather('giá vàng', { pause: 0, fetcher: async () => { n += 1; return { ok: false, status: 429 }; } });
  assert.equal(n, 2); assert.equal(g.results.length, 0); assert.match(g.errors[0], /429/);
});

test('Gọi đủ thì không vượt giới hạn và chỉ gửi cụm từ khóa', async () => {
  const urls = [];
  const g = await gather('giá vàng', { pause: 0, fetcher: async (u) => { urls.push(u); return reply(Array.from({ length: 10 }, (_, i) => `giá vàng loại ${i}`)); } });
  assert.equal(g.calls, urls.length); assert.ok(g.calls <= MAX_CALLS);
  for (const u of urls) assert.deepEqual([...u.searchParams.keys()].filter((k) => !['client', 'hl', 'gl', 'q', 'ds'].includes(k)), []);
});

test('Nghe thử: lấy đúng đoạn, đúng giọng, chưa có script thì dùng câu đọc thử', () => {
  const s = { segments: [{ speaker: 'CAU', voice_text: '[happy] Chào.' }, { speaker: 'CUNG', text: 'Ừ.' }] };
  assert.deepEqual(pick(s, null, 2).lines, [['cau', '[happy] Chào.'], ['cung', 'Ừ.']]);
  assert.deepEqual(toLines('CẦU: Một\nCUNG: Hai'), [['cau', 'Một'], ['cung', 'Hai']]);
  const d = { recommended: 'H01', angles: [{ id: 'H01', hook: 'x', vo_sample: ['A.', 'B.'] }, { id: 'H02', vo_sample: 'C.' }] };
  assert.equal(pick(null, d).lines.length, 2);
  assert.deepEqual(pick(null, d, 1, 'H02').lines, [['narrator', 'C.']]);
  assert.equal(pick(null, null), null);
});

test('Nghe thử mặc định luôn khóa VieNeu, kể cả khi cấu hình ghi bộ đọc khác', () => {
  const base = { engine: 'auto', voices: { cau: { giong: 'a', engine: 'voicestudio' } } };
  const c = voiceConfig(base, [['cau', 'x'], ['la', 'y']], false);
  assert.equal(c.engine, 'vieneu'); assert.equal(c.voices.cau.engine, undefined); assert.ok(c.voices.la.preset);
  assert.equal(voiceConfig(base, [['cau', 'x']], true).engine, 'auto');
});
