#!/usr/bin/env node
/**
 * Portable Cross-Platform Installer for Content Creator Suite (HCT-ICE)
 *
 * Works on Windows, macOS, and Linux, and configures Antigravity, Claude Code, Codex, and Cursor
 * with paths dynamically resolved to wherever this suite is installed.
 *
 * Usage:
 *   node install.mjs [options]
 *
 * Options:
 *   --workspace <dir>       Target workspace root (default: this suite folder itself — standalone safe)
 *   --platform <list>       Comma-separated: all | antigravity | claude | codex | cursor (default: all)
 *   --video-suite <dir>     Where video-skills-suite (edit room) lives; found automatically when omitted
 *   --auto-sync             Let this machine pull community skills from GitHub (install and npm run ice); remembered
 *   --no-auto-sync          Turn that off again (default: off, new skills arrive with git pull)
 *   --no-sync / --offline   Skip pulling community skills this time
 *   --skip-system           Do not install missing Python / Git / yt-dlp
 *   --relink                Only rewire paths and links (no network, no system install, no doctor)
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { applyBinPaths, findEditSuite, findPython, isEditSuite, readJson } from './scripts/lib/paths.mjs';
import { ensureSystemDeps } from './scripts/lib/system-deps.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const suiteRoot = __dirname;
const baseConfig = JSON.parse(fs.readFileSync(path.join(suiteRoot, 'pipeline.config.json'), 'utf8'));

const args = process.argv.slice(2);
const hasFlag = (f) => args.includes(f);
const getArg = (f, fallback = null) => {
  const idx = args.indexOf(f);
  return idx !== -1 && args[idx + 1] && !args[idx + 1].startsWith('--') ? args[idx + 1] : fallback;
};

const toPosix = (p) => p.replace(/\\/g, '/');
const relPosix = (from, to) => {
  const r = toPosix(path.relative(from, to));
  return r === '' ? '.' : r;
};

// Default workspaceRoot is suiteRoot itself so it never overwrites a parent workspace's AGENTS.md
const previous = readJson(path.join(suiteRoot, 'workspace.local.json'));
const relink = hasFlag('--relink');
// Khi nối lại, giữ workspace đã chọn trước đó nếu nó còn tồn tại
const savedWorkspace = relink && previous.workspaceRoot ? path.resolve(suiteRoot, previous.workspaceRoot) : null;
const workspaceRoot = path.resolve(getArg('--workspace', savedWorkspace && fs.existsSync(savedWorkspace) ? savedWorkspace : suiteRoot));
const platformArg = getArg('--platform', relink && previous.platforms?.length ? previous.platforms.join(',') : 'all').toLowerCase();
const platforms = platformArg === 'all'
  ? ['antigravity', 'claude', 'codex', 'cursor']
  : platformArg.split(',').map((s) => s.trim()).filter(Boolean);
const autoSync = hasFlag('--no-auto-sync') ? false : hasFlag('--auto-sync') || previous.autoSync === true;
const noSync = !autoSync || relink || hasFlag('--no-sync') || hasFlag('--offline');

const videoSuiteArg = getArg('--video-suite');
if (videoSuiteArg) {
  if (!isEditSuite(path.resolve(videoSuiteArg))) {
    console.error(`Không phải bộ Edit (video-skills-suite): ${path.resolve(videoSuiteArg)}`);
    process.exit(1);
  }
  process.env.VIDEO_SKILLS_SUITE = path.resolve(videoSuiteArg);
}
const editSuite = findEditSuite();

applyBinPaths();
let python = findPython();
let binPaths = (previous.binPaths || []).filter((p) => fs.existsSync(p));
if (!relink && !hasFlag('--skip-system')) {
  console.log('[Hệ thống] Kiểm tra và tự cài phần còn thiếu...');
  const deps = ensureSystemDeps();
  python = deps.python;
  binPaths = [...new Set([...binPaths, ...deps.binPaths])];
  console.log('');
}

if (!noSync) {
  console.log('[0/4] Tự động kiểm tra & cập nhật bản skill mới nhất từ GitHub (autoSync đang bật; thêm --offline để bỏ qua)...\n');
  const syncRes = spawnSync(process.execPath, [path.join(suiteRoot, 'scripts', 'sync-upstream.mjs'), 'sync'], {
    stdio: 'inherit',
  });
  if (syncRes.status !== 0) {
    console.warn('Cảnh báo: Không kết nối được GitHub — tự động dùng bản ổn định local.\n');
  }
}

const suiteRelFromWorkspace = relPosix(workspaceRoot, suiteRoot);
const suitePrefixCmd = suiteRelFromWorkspace === '.' ? 'npm' : `npm --prefix "${suiteRelFromWorkspace}"`;
const guideRel = suiteRelFromWorkspace === '.' ? 'SYSTEM_GUIDE_VI.md' : `${suiteRelFromWorkspace}/SYSTEM_GUIDE_VI.md`;
const masterPromptRel = suiteRelFromWorkspace === '.' ? 'MASTER_PROMPT_VI.md' : `${suiteRelFromWorkspace}/MASTER_PROMPT_VI.md`;
const routerRel = suiteRelFromWorkspace === '.'
  ? '00-orchestrator/content-pipeline-router/SKILL.md'
  : `${suiteRelFromWorkspace}/00-orchestrator/content-pipeline-router/SKILL.md`;
const configRel = suiteRelFromWorkspace === '.' ? 'pipeline.config.json' : `${suiteRelFromWorkspace}/pipeline.config.json`;

console.log('=== CONTENT CREATOR SUITE (HCT-ICE) — PORTABLE INSTALLER ===');
console.log(`Suite Root     : ${suiteRoot}`);
console.log(`Workspace Root : ${workspaceRoot}`);
console.log(`Edit Suite     : ${editSuite || 'chưa tìm thấy (vẫn viết script được; bàn giao và tách lời video cần bộ này)'}`);
console.log(`Platforms      : ${platforms.join(', ')}\n`);

fs.mkdirSync(workspaceRoot, { recursive: true });
fs.mkdirSync(path.join(suiteRoot, 'ice-workspace'), { recursive: true });

// 1. Write workspace.local.json
const localConfig = {
  installedAt: new Date().toISOString(),
  workspaceRoot: relPosix(suiteRoot, workspaceRoot),
  platforms,
  autoSync,
  iceWorkspace: baseConfig.defaultWorkspacePaths.iceWorkspace,
  suiteRoot,
  videoSuite: editSuite ? relPosix(suiteRoot, editSuite) : baseConfig.defaultWorkspacePaths.videoSuite,
  // Lệnh chung như "python" thì để dò lại mỗi lần; chỉ lưu khi là đường dẫn riêng của máy này
  pythonBin: python && path.isAbsolute(python.cmd) ? python.cmd : null,
  binPaths,
};
fs.writeFileSync(path.join(suiteRoot, 'workspace.local.json'), JSON.stringify(localConfig, null, 2) + '\n', 'utf8');
console.log('[1/4] Wrote local workspace binding: workspace.local.json');

// 2. Discover all modular skills across 7 groups
const discoveredSkills = [];
for (const group of baseConfig.skillGroups) {
  const groupDir = path.join(suiteRoot, group);
  if (!fs.existsSync(groupDir)) continue;
  for (const entry of fs.readdirSync(groupDir, { withFileTypes: true })) {
    const skillDir = path.join(groupDir, entry.name);
    if (entry.isDirectory() && fs.existsSync(path.join(skillDir, 'SKILL.md'))) {
      discoveredSkills.push({ name: entry.name, group, dir: skillDir });
    }
  }
}

function linkOrCopySkill(srcDir, destDir) {
  fs.mkdirSync(path.dirname(destDir), { recursive: true });
  // Không kiểm tra existsSync trước: liên kết của vị trí cũ bị "gãy" thì existsSync trả về false
  removeLinkOrDir(destDir);
  try {
    fs.symlinkSync(srcDir, destDir, process.platform === 'win32' ? 'junction' : 'dir');
    return 'linked';
  } catch {
    fs.cpSync(srcDir, destDir, { recursive: true });
    return 'copied';
  }
}

/** Liên kết thì chỉ gỡ liên kết, không bao giờ xóa nội dung skill mà nó trỏ tới. */
function removeLinkOrDir(target) {
  const stat = fs.lstatSync(target, { throwIfNoEntry: false });
  if (!stat) return;
  if (stat.isSymbolicLink()) fs.unlinkSync(target);
  else fs.rmSync(target, { recursive: true, force: true });
}

function removeBrokenLinks(dir) {
  if (!fs.existsSync(dir)) return;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const link = path.join(dir, entry.name);
    if (entry.isSymbolicLink() && !fs.existsSync(link)) fs.unlinkSync(link);
  }
}

/** Cài vào workspace khác: giữ lại AGENTS.md / CLAUDE.md riêng của workspace đó trước khi ghi. */
function writeGenerated(file, content) {
  if (workspaceRoot !== suiteRoot && fs.existsSync(file) && !fs.readFileSync(file, 'utf8').includes('Content Creator Suite')) {
    const backup = `${file}.truoc-content-creator`;
    if (!fs.existsSync(backup)) fs.copyFileSync(file, backup);
    console.log(`  INFO Đã giữ bản cũ: ${backup}`);
  }
  fs.writeFileSync(file, content, 'utf8');
}

// AGENTS.md và CLAUDE.md nằm trong git: nội dung phải giống nhau trên mọi máy (không ghi vị trí bộ Edit, số skill...),
// nếu không thì git pull sẽ bị chặn. Vị trí của máy này nằm trong workspace.local.json.

// 3. Configure AI platforms
console.log(`[2/4] Wiring ${discoveredSkills.length} modular skills across ${baseConfig.skillGroups.length} groups...`);

if (platforms.includes('antigravity') || platforms.includes('codex')) {
  const agentsDir = path.join(workspaceRoot, '.agents');
  fs.mkdirSync(agentsDir, { recursive: true });
  const entries = baseConfig.skillGroups.map((group) => ({
    path: suiteRelFromWorkspace === '.' ? group : `${suiteRelFromWorkspace}/${group}`,
  }));
  fs.writeFileSync(path.join(agentsDir, 'skills.json'), JSON.stringify({ entries }, null, 2) + '\n', 'utf8');
  console.log(`  OK  Antigravity / Codex -> ${relPosix(workspaceRoot, path.join(agentsDir, 'skills.json'))}`);
}

if (platforms.includes('claude')) {
  const claudeSkillsDir = path.join(workspaceRoot, '.claude', 'skills');
  let mode = 'linked';
  removeBrokenLinks(claudeSkillsDir);
  for (const skill of discoveredSkills) {
    mode = linkOrCopySkill(skill.dir, path.join(claudeSkillsDir, skill.name));
  }
  const claudeMd = `# Quy tắc Vận hành Content Creator Suite (Claude Code — Chuẩn Tiếng Việt)\n\nLuôn tuân thủ quy trình 3 cổng duyệt (G1 → G2 → G3) tại [AGENTS.md](./AGENTS.md) và sổ tay hệ thống tại [SYSTEM_GUIDE_VI.md](./${guideRel}).\nCác skill độc lập đã được nối tại \`.claude/skills/\` theo 7 bộ phận chuẩn hóa. Đầu ra cuối luôn là **script + voice over đúng vibe** (gói \`ice-handoff-3\`) bàn giao sang bộ Edit. Bản riêng đứng trước bản mẫu: trước khi đọc một file tham chiếu, kiểm tra \`private/<cùng đường dẫn>\`. Có thì đọc file đó thay cho file trong kho. File trong kho chỉ là bản mẫu chung. Luôn giao tiếp, trình duyệt và viết nội dung bằng **Tiếng Việt tự nhiên**.\n`;
  writeGenerated(path.join(workspaceRoot, 'CLAUDE.md'), claudeMd);
  console.log(`  OK  Claude Code -> .claude/skills (${discoveredSkills.length} skills ${mode}) + CLAUDE.md`);
}

if (platforms.includes('cursor')) {
  const cursorRulesDir = path.join(workspaceRoot, '.cursor', 'rules');
  fs.mkdirSync(cursorRulesDir, { recursive: true });
  const mdc = `---
description: Quy tắc Hệ thống Thiết kế Nội dung Content Creator Suite (HCT-ICE — Chuẩn Tiếng Việt)
alwaysApply: true
---

Khi xử lý mọi yêu cầu tìm chủ đề, săn trend, nghiên cứu sâu, sáng tạo hook, viết kịch bản tiếng Việt hoặc xuất gói bàn giao video trong workspace này:
1. Luôn giao tiếp, trình duyệt và viết nội dung bằng **Tiếng Việt tự nhiên, bản địa** (không nén kịch bản/caption theo Caveman).
2. Đọc \`AGENTS.md\` ở thư mục gốc và sổ tay vận hành \`${guideRel}\`.
3. Kích hoạt \`${routerRel}\` trước tiên, chọn đúng 1 trong 6 hướng trong \`${configRel}\` và chỉ nạp các skill của đúng công đoạn đang chạy.
4. Tôn trọng tuyệt đối 3 cổng duyệt G1 → G2 → G3 và luôn dùng nút chọn click chuột (\`ask_question\`) khi chờ người dùng chốt.
`;
  fs.writeFileSync(path.join(cursorRulesDir, 'content-pipeline.mdc'), mdc, 'utf8');
  console.log('  OK  Cursor -> .cursor/rules/content-pipeline.mdc');
}

// 4. Generate dynamic AGENTS.md
const agentsMd = `# Quy tắc Vận hành Hệ thống Content Creator Suite (HCT-ICE — Chuẩn Tiếng Việt)

> File này được tự động sinh bởi \`install.mjs\` khi cài đặt; đừng sửa tay.
> Chuyển thư mục đi đâu cũng dùng được: lệnh \`${suitePrefixCmd} run ice\` tự nối lại đường dẫn khi thấy vị trí đã đổi. Máy mới thì chạy \`install.cmd\` (Windows) hoặc \`install.sh\` một lần để tự cài phần còn thiếu.

- **Sổ tay vận hành chi tiết 7 bộ phận & 3 cổng duyệt:** \`${guideRel}\`
- **Master Prompt khởi chạy nhanh công việc:** \`${masterPromptRel}\`
- **Ngôn ngữ thống nhất:** AI Agent luôn giao tiếp, phân tích, viết kịch bản và trình duyệt bằng **Tiếng Việt tự nhiên (Human-First Vietnamese)** — giữ nguyên tên kỹ thuật, ID (\`T01\`, \`H01\`, \`VB01\`), lệnh CLI và đường dẫn file.
- **Giao diện hỏi–đáp dạng Click chuột (Bắt buộc):** Mọi điểm dừng ở 3 cổng duyệt (**G1 Chọn đề tài**, **G2 Chọn hướng kể & Hook**, **G3 Duyệt script + voice over**) bắt buộc dùng công cụ lựa chọn click chuột (\`ask_question\` / \`AskUserQuestion\`) đặt phương án khuyến nghị lên đầu.
- **Bản riêng đứng trước bản mẫu:** trước khi đọc một file tham chiếu, kiểm tra \`private/<cùng đường dẫn>\`. Có thì đọc file đó thay cho file trong kho. File trong kho chỉ là bản mẫu chung.
- **Đầu ra cuối:** script + voice over đúng vibe (\`deliverable: script-vo\`, gói \`ice-handoff-3\`) bàn giao vào \`00-intake/script/\` của dự án trong bộ Edit (\`video-skills-suite\`, tự tìm vị trí). Lệnh của bộ Edit gọi qua \`${suitePrefixCmd} run edit -- <lệnh>\`. Bản dựng chi tiết camera/cast chỉ khi người dùng yêu cầu.
- **Tự học:** \`feedback\` nguyên văn → \`learn-suggest\` → \`lesson confirm\` (tự ghi luật vào SKILL.md) → \`golden\` cho bản mẫu chuẩn.
- **Skill cộng đồng:** bản mới về cùng \`git pull\`. Kéo thẳng từ GitHub bằng \`${suitePrefixCmd} run skills:sync\`; máy nào muốn tự kéo thì đặt \`"autoSync": true\` trong \`workspace.local.json\` (mặc định tắt).

## Bản đồ 7 Bộ phận Modular

- \`00-orchestrator\`: Điều phối trung tâm (\`content-pipeline-router\`) & Smart Guided Workflow (\`ice-guided-workflow\`)
- \`01-research-and-strategy\`: Trend Radar G1, Deep Research Evidence-First + Marketing & Social Research (GitHub)
- \`02-hooks-and-creative\`: Creative Direction G2 (Hook, 15 Format, 10 Voice) + Social Hooks & Story/Dialogue/Humor (GitHub)
- \`03-vietnamese-writing-humanize\`: Viết Human-First Tiếng Việt + 11 skill khử mùi AI / văn dịch tiếng Việt (GitHub)
- \`04-spoken-and-production-script\`: Script + Voice Over G3 (\`script-vo\`) + Spoken Script & Video Scriptwriter (GitHub)
- \`05-qa-and-editorial-memory\`: Kiểm duyệt 12 Hard Gates / Rubric 100 (\`ice-editorial-qa\`) & Học Biên tập Thích ứng V1.0.3 (\`ice-editorial-memory\`)
- \`06-handoff-and-efficiency\`: Xuất gói \`ice-handoff-3\` và \`handoff\` vào bộ Edit + \`caveman-compress\` (chỉ dùng nội bộ, cấm nén kịch bản)

## Quy trình Bắt buộc (3 Cổng Duyệt G1 → G2 → G3)

1. Luôn khởi động từ \`${routerRel}\` và \`00-orchestrator/ice-guided-workflow/SKILL.md\`.
2. **Không nạp toàn bộ skill cùng lúc** — chỉ nạp các skill thuộc đúng công đoạn đang chạy theo \`${configRel}\`.
3. Lưu toàn bộ trạng thái vào \`ice-workspace/\` qua \`${suitePrefixCmd} run ice -- <command>\` (không sửa file engine để lưu dữ liệu tập).
4. Ghi nguyên văn phản hồi user bằng \`feedback\` trước khi \`reopen\`; gọi \`learn-context\` đúng \`--vibe\` trước mỗi cổng duyệt.
5. Chỉ gọi \`export\` và \`handoff <ID> --project <du-an>\` sau khi G3 đã được người dùng duyệt (\`APPROVED_SCRIPT_ONLY\`). Không tự chạy render hoặc xuất bản.
6. Chọn vibe ở G1 và viết VO theo \`00-orchestrator/ice-guided-workflow/references/vibes.md\`; đọc khối “Bài học bắt buộc” cuối mỗi SKILL.md.

## Lệnh Quản trị Nhanh

- Kiểm tra môi trường & danh sách skill: \`${suitePrefixCmd} run doctor\`
- Chạy CLI ICE (có tự động sync GitHub): \`${suitePrefixCmd} run ice -- status <ID>\`
- Xem 15 nguồn GitHub / Kiểm tra / Đồng bộ thủ công: \`${suitePrefixCmd} run skills:sources\` · \`${suitePrefixCmd} run skills:check\` · \`${suitePrefixCmd} run skills:sync\`
- Chạy bộ kiểm thử đơn vị (unittest): \`${suitePrefixCmd} test\`
`;

writeGenerated(path.join(workspaceRoot, 'AGENTS.md'), agentsMd);
console.log('[3/4] Generated dynamic AGENTS.md');
console.log('[4/4] Hoàn tất nối đường dẫn.');
if (!relink) {
  const doctor = spawnSync(process.execPath, [path.join(suiteRoot, 'scripts', 'doctor.mjs')], { stdio: 'inherit' });
  process.exitCode = doctor.status ?? 1;
}
