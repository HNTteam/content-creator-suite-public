#!/usr/bin/env node
/**
 * Local 48h RSS Auto-Research Radar (finance, commodities, everyday economy)
 *
 * Fetches Google News RSS + 5 international YouTube RSS feeds (zero API keys, zero npm deps),
 * filters strictly within 48h, deduplicates against ice-workspace/research-history.json,
 * flags items containing concrete numbers/percentages (Luật 2), and saves a clean G1 digest.
 *
 * Usage:
 *   npm run research:scan [-- --hours 48 --limit 30 --no-save-history]
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const suiteRoot = path.resolve(__dirname, '..');
const sourcesPath = path.join(
  suiteRoot,
  '01-research-and-strategy',
  'ice-auto-research-radar',
  'references',
  'rss-sources-hct.json',
);
const workspaceDir = path.join(suiteRoot, 'ice-workspace');
const historyPath = path.join(workspaceDir, 'research-history.json');
const outputPath = path.join(workspaceDir, 'research-radar-latest.json');

const args = process.argv.slice(2);
const hasFlag = (f) => args.includes(f);
const getArg = (f, fallback) => {
  const idx = args.indexOf(f);
  return idx !== -1 && args[idx + 1] && !args[idx + 1].startsWith('--') ? args[idx + 1] : fallback;
};

const windowHours = Number(getArg('--hours', '48'));
const limit = Number(getArg('--limit', '30'));
const noSaveHistory = hasFlag('--no-save-history');

const cfg = JSON.parse(fs.readFileSync(sourcesPath, 'utf8'));
fs.mkdirSync(workspaceDir, { recursive: true });

const history = fs.existsSync(historyPath)
  ? JSON.parse(fs.readFileSync(historyPath, 'utf8'))
  : { seenLinks: {} };

const decodeXml = (s = '') => s
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/<[^>]+>/g, ' ')
  .replace(/&amp;/g, '&')
  .replace(/&lt;/g, '<')
  .replace(/&gt;/g, '>')
  .replace(/&quot;/g, '"')
  .replace(/&#39;/g, "'")
  .replace(/\s+/g, ' ')
  .trim();

const tagVal = (block, tag) => {
  const m = block.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)<\\/${tag}>`, 'i'));
  return m ? decodeXml(m[1]) : '';
};

const hasConcreteNumber = (text) => /(\d+([.,]\d+)?\s*(%|USD|đồng|tỷ|triệu|nghìn|tấn|thùng|năm|tháng|ngày|giờ|phút|lần|điểm|x))/i.test(text);

const feeds = [
  ...(cfg.googleNewsFeeds || []).map((f) => ({ ...f, kind: 'google_news' })),
  ...(cfg.youtubeFeeds || []).map((f) => ({ ...f, kind: 'youtube', pillarHint: ['C01', 'C03', 'C05'], layerHint: 'A' })),
];

const cutoffMs = Date.now() - windowHours * 60 * 60 * 1000;
const collected = [];
const failedFeeds = [];

console.log(`=== AUTO RESEARCH RADAR (${windowHours}h) ===\n`);

for (const feed of feeds) {
  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12000);
    const res = await fetch(feed.url, {
      signal: controller.signal,
      headers: { 'User-Agent': 'Content-Creator-Radar/3.0' },
    });
    clearTimeout(timer);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const xml = await res.text();
    const isAtom = /<entry[\s>]/i.test(xml);
    const blocks = isAtom
      ? (xml.match(/<entry[\s\S]*?<\/entry>/gi) || [])
      : (xml.match(/<item[\s\S]*?<\/item>/gi) || []);

    let feedCount = 0;
    for (const block of blocks) {
      const title = tagVal(block, 'title');
      const linkMatch = isAtom ? block.match(/<link[^>]+href="([^"]+)"/i) : null;
      const link = (linkMatch ? linkMatch[1] : tagVal(block, 'link')).trim();
      const pubStr = isAtom ? (tagVal(block, 'published') || tagVal(block, 'updated')) : tagVal(block, 'pubDate');
      const pubMs = pubStr ? Date.parse(pubStr) : 0;
      if (!title || !link || (pubMs && pubMs < cutoffMs)) continue;
      if (history.seenLinks[link]) continue;

      const summary = (tagVal(block, 'media:description') || tagVal(block, 'description')).slice(0, 320);
      const numericSignal = hasConcreteNumber(`${title} ${summary}`);
      collected.push({
        sourceId: feed.id,
        sourceLabel: feed.label,
        kind: feed.kind,
        pillarHint: feed.pillarHint || [],
        layerHint: feed.layerHint || 'A',
        title,
        link,
        published: pubMs ? new Date(pubMs).toISOString() : null,
        hasNumericSignal: numericSignal,
        summary,
      });
      feedCount++;
    }
    console.log(`  OK   ${feed.id.padEnd(32)} -> ${feedCount} tin mới`);
  } catch (err) {
    failedFeeds.push({ id: feed.id, error: err.message });
    console.log(`  SKIP ${feed.id.padEnd(32)} -> ${err.message}`);
  }
}

// Deduplicate within current run and prioritize items with concrete numbers + newest timestamp
const uniqueMap = new Map();
for (const item of collected) {
  if (!uniqueMap.has(item.link)) uniqueMap.set(item.link, item);
}
const sorted = [...uniqueMap.values()].sort((a, b) => {
  if (a.hasNumericSignal !== b.hasNumericSignal) return a.hasNumericSignal ? -1 : 1;
  return (Date.parse(b.published || 0) || 0) - (Date.parse(a.published || 0) || 0);
});

const selected = sorted.slice(0, limit);
const digest = {
  generatedAt: new Date().toISOString(),
  windowHours,
  totalFetchedFresh: sorted.length,
  exportedCount: selected.length,
  failedFeeds,
  vibeStandard: 'references/vibe-v3-hct.md (ưu tiên bản trong private/)',
  items: selected,
};

fs.writeFileSync(outputPath, JSON.stringify(digest, null, 2) + '\n', 'utf8');

if (!noSaveHistory && selected.length > 0) {
  const nowIso = new Date().toISOString();
  for (const item of selected) {
    history.seenLinks[item.link] = nowIso;
  }
  fs.writeFileSync(historyPath, JSON.stringify(history, null, 2) + '\n', 'utf8');
}

console.log(`\nĐã lọc được ${selected.length}/${sorted.length} tin mới (${selected.filter((x) => x.hasNumericSignal).length} tin có số liệu cụ thể).`);
console.log(`File đầu ra cho G1: ${outputPath}`);
