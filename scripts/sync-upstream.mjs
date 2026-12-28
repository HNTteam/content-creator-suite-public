#!/usr/bin/env node
/**
 * Upstream GitHub Registry & Auto-Sync Tool for Content Creator Suite
 *
 * Dual-mode architecture (matching video-skills-suite):
 *   - Local stable snapshot (offline-safe, works out of the box)
 *   - GitHub upstream sync (pulls latest official skill updates on demand or automatically)
 *
 * Usage:
 *   node scripts/sync-upstream.mjs sources                          List all 15 GitHub repositories
 *   node scripts/sync-upstream.mjs check                            Check GitHub for newer skill commits (read-only)
 *   node scripts/sync-upstream.mjs sync [--force] [--only <id>]     Pull latest skills from GitHub into local suite
 *   node scripts/sync-upstream.mjs auto [--cooldown-min 60]         Auto-check & sync with cooldown (offline-safe)
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { applyBinPaths } from './lib/paths.mjs';

applyBinPaths();

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const suiteRoot = path.resolve(__dirname, '..');
const registryPath = path.join(suiteRoot, 'sources.registry.json');
const lockPath = path.join(suiteRoot, 'upstream.lock.json');

const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, ''));
const registry = readJson(registryPath);
const lock = fs.existsSync(lockPath)
  ? readJson(lockPath)
  : { schemaVersion: 1, skillsUpstream: {} };
delete lock.lastCheckedAt;

// Giờ kiểm tra gần nhất là chuyện của từng máy: để ở file git bỏ qua, không đụng upstream.lock.json khi không có gì mới
const checkStatePath = path.join(suiteRoot, '.sync-state.json');
function lastCheckedAt() {
  try { return JSON.parse(fs.readFileSync(checkStatePath, 'utf8')).lastCheckedAt || null; } catch { return null; }
}
const markChecked = () => fs.writeFileSync(checkStatePath, `${JSON.stringify({ lastCheckedAt: new Date().toISOString() })}\n`, 'utf8');

const [command = 'check', ...rest] = process.argv.slice(2);
const hasFlag = (f) => rest.includes(f);
const getArg = (f, fallback = null) => {
  const idx = rest.indexOf(f);
  return idx !== -1 && rest[idx + 1] && !rest[idx + 1].startsWith('--') ? rest[idx + 1] : fallback;
};

function getRemoteHead(gitUrl) {
  const res = spawnSync('git', ['ls-remote', gitUrl, 'HEAD'], { encoding: 'utf8', timeout: 10000 });
  if (res.status !== 0) {
    return { ok: false, error: (res.stderr || 'git ls-remote failed').trim() };
  }
  const sha = (res.stdout || '').trim().split(/\s+/)[0];
  return sha ? { ok: true, sha } : { ok: false, error: 'Empty remote HEAD' };
}

function normalizeSkillName(destPath, destName) {
  const skillMd = path.join(destPath, 'SKILL.md');
  if (!fs.existsSync(skillMd)) return;
  let content = fs.readFileSync(skillMd, 'utf8');
  if (/^---[\s\S]*?---/m.test(content)) {
    if (/^name:\s*.+$/m.test(content)) {
      content = content.replace(/^name:\s*.+$/m, `name: ${destName}`);
    } else {
      content = content.replace(/^---\r?\n/, `---\nname: ${destName}\n`);
    }
    fs.writeFileSync(skillMd, content, 'utf8');
  }
}

/** Mục bị loại trong registry ("exclude"): đường dẫn tính từ gốc skill, không bao giờ được chép về. */
const isExcluded = (rel, exclude) => exclude.some((x) => rel === x || rel.startsWith(`${x}/`));
const LICENSE_FILE = /^(LICEN[CS]E|COPYING|NOTICE)([.-].*)?$/i;
const hasLicense = (dir) => fs.readdirSync(dir).some((n) => /^(LICEN[CS]E|COPYING)(?!-NOTICE)/i.test(n));

/** Skill lấy từ thư mục con thường thiếu giấy phép: chép từ gốc kho nguồn, hoặc giữ ghi chú LICENSE-NOTICE.md của mình. */
function copySkill(src, dest, repoRoot, exclude) {
  const noteFile = path.join(dest, 'LICENSE-NOTICE.md');
  const note = fs.existsSync(noteFile) ? fs.readFileSync(noteFile) : null;
  copyDirClean(src, dest, exclude);
  if (hasLicense(dest)) return;
  for (const name of fs.readdirSync(repoRoot).filter((n) => LICENSE_FILE.test(n))) {
    if (!fs.existsSync(path.join(dest, name))) fs.copyFileSync(path.join(repoRoot, name), path.join(dest, name));
  }
  if (note && !hasLicense(dest)) fs.writeFileSync(noteFile, note);
}

function copyDirClean(src, dest, exclude = []) {
  if (fs.existsSync(dest)) {
    fs.rmSync(dest, { recursive: true, force: true });
  }
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.cpSync(src, dest, {
    recursive: true,
    filter: (sourcePath) => path.basename(sourcePath) !== '.git'
      && !isExcluded(path.relative(src, sourcePath).replace(/\\/g, '/'), exclude),
  });
}

function syncSkillRepo(item, tmpBase) {
  const cloneDir = path.join(tmpBase, item.id);
  const needsFullRoot = item.syncRules.some((r) => r.mode === 'root' || r.sourceSubdir === '.');
  const sparsePaths = [...new Set(item.syncRules.map((r) => r.sourceSubdir).filter((s) => s && s !== '.'))];

  if (needsFullRoot) {
    console.log(`  -> Shallow-cloning ${item.gitUrl}...`);
    const clone = spawnSync('git', ['clone', '--depth', '1', item.gitUrl, cloneDir], {
      encoding: 'utf8',
      timeout: 60000,
    });
    if (clone.status !== 0) {
      throw new Error(`Failed to clone ${item.gitUrl}: ${(clone.stderr || '').trim()}`);
    }
  } else {
    console.log(`  -> Sparse-cloning ${item.gitUrl} (${sparsePaths.join(', ')})...`);
    const clone = spawnSync(
      'git',
      ['clone', '--depth', '1', '--filter=blob:none', '--sparse', item.gitUrl, cloneDir],
      { encoding: 'utf8', timeout: 60000 },
    );
    if (clone.status !== 0) {
      throw new Error(`Failed to clone ${item.gitUrl}: ${(clone.stderr || '').trim()}`);
    }
    if (sparsePaths.length > 0) {
      const sp = spawnSync('git', ['-C', cloneDir, 'sparse-checkout', 'set', ...sparsePaths], {
        encoding: 'utf8',
        timeout: 60000,
      });
      if (sp.status !== 0) {
        throw new Error(`Failed sparse-checkout for ${item.id}: ${(sp.stderr || '').trim()}`);
      }
    }
  }

  const sha = spawnSync('git', ['-C', cloneDir, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).stdout.trim();
  const commitDate = spawnSync('git', ['-C', cloneDir, 'log', '-1', '--format=%cI'], { encoding: 'utf8' }).stdout.trim();

  const targetDir = path.join(suiteRoot, item.targetGroup);
  fs.mkdirSync(targetDir, { recursive: true });

  let copiedCount = 0;
  for (const rule of item.syncRules) {
    const srcPath = rule.mode === 'root' || rule.sourceSubdir === '.'
      ? cloneDir
      : path.join(cloneDir, rule.sourceSubdir);
    if (!fs.existsSync(srcPath)) {
      console.warn(`  WARN ${item.id}: missing path "${rule.sourceSubdir}" in repo`);
      continue;
    }

    if (rule.mode === 'single' || rule.mode === 'root') {
      const destPath = path.join(targetDir, rule.destName);
      copySkill(srcPath, destPath, cloneDir, item.exclude || []);
      normalizeSkillName(destPath, rule.destName);
      copiedCount++;
    } else if (rule.mode === 'children') {
      for (const child of fs.readdirSync(srcPath, { withFileTypes: true })) {
        if (!child.isDirectory()) continue;
        const childSrc = path.join(srcPath, child.name);
        if (!fs.existsSync(path.join(childSrc, 'SKILL.md'))) continue;
        const destName = `${rule.prefix || ''}${child.name}`;
        const destPath = path.join(targetDir, destName);
        copySkill(childSrc, destPath, cloneDir, item.exclude || []);
        normalizeSkillName(destPath, destName);
        copiedCount++;
      }
    }
  }

  lock.skillsUpstream[item.id] = {
    repo: item.repo,
    targetGroup: item.targetGroup,
    commit: sha,
    commitDate,
    syncedAt: new Date().toISOString(),
  };

  console.log(`  OK   ${item.id.padEnd(34)} synced ${copiedCount} skill(s) -> ${item.targetGroup} (${sha.slice(0, 7)})`);
}

if (command === 'sources') {
  console.log('=== 15 GITHUB REPOSITORIES IN CONTENT CREATOR SUITE ===\n');
  console.log('[A] Agent Skills Upstream (auto-syncable via "npm run skills:sync"):');
  for (const s of registry.skillsUpstream) {
    const localSha = lock.skillsUpstream?.[s.id]?.commit?.slice(0, 7) || 'pending';
    console.log(`  - ${s.id.padEnd(34)} | ${s.repo} (local: ${localSha}) -> ${s.targetGroup}`);
  }
  console.log('\n[B] Research Methodology References (not bulk-installed):');
  for (const ref of registry.referenceUpstream || []) {
    console.log(`  - ${ref.id.padEnd(34)} | ${ref.repo} -> ${ref.appliedIn}`);
  }
  process.exit(0);
}

if (command === 'check') {
  console.log('=== KIỂM TRA CẬP NHẬT SKILL TỪ GITHUB ===\n');
  let updatesAvailable = 0;
  let offlineCount = 0;

  for (const item of registry.skillsUpstream) {
    const localSha = lock.skillsUpstream?.[item.id]?.commit || '';
    const remote = getRemoteHead(item.gitUrl);
    if (!remote.ok) {
      offlineCount++;
      console.log(`  OFFLINE ${item.id.padEnd(34)} -> Dùng snapshot local (${localSha.slice(0, 7) || 'n/a'})`);
      continue;
    }
    if (remote.sha === localSha) {
      console.log(`  LATEST  ${item.id.padEnd(34)} -> ${remote.sha.slice(0, 7)} (${item.repo})`);
    } else {
      updatesAvailable++;
      console.log(`  UPDATE! ${item.id.padEnd(34)} -> local ${localSha.slice(0, 7) || 'none'} => GitHub ${remote.sha.slice(0, 7)}`);
    }
  }

  markChecked();

  if (updatesAvailable > 0) {
    console.log(`\nCó ${updatesAvailable} nguồn skill trên GitHub có bản mới. Chạy: npm run skills:sync`);
  } else if (offlineCount > 0) {
    console.log('\nKhông có kết nối mạng — bản snapshot local đang hoạt động ổn định.');
  } else {
    console.log('\nToàn bộ skill đã đồng bộ mới nhất với GitHub.');
  }
  process.exit(0);
}

if (command === 'sync' || command === 'auto') {
  const isAuto = command === 'auto';
  const force = hasFlag('--force');
  const onlyId = getArg('--only');
  const cooldownMin = Number(getArg('--cooldown-min', isAuto ? '60' : '0'));

  const checkedAt = lastCheckedAt();
  if (isAuto && !force && cooldownMin > 0 && checkedAt) {
    const elapsedMin = (Date.now() - new Date(checkedAt).getTime()) / 60000;
    if (elapsedMin >= 0 && elapsedMin < cooldownMin) {
      console.log(`[Auto-Sync] Đã kiểm tra GitHub ${Math.round(elapsedMin)} phút trước (cooldown ${cooldownMin}p) — dùng bản local.`);
      process.exit(0);
    }
  }

  const targets = onlyId
    ? registry.skillsUpstream.filter((x) => x.id === onlyId)
    : registry.skillsUpstream;

  if (targets.length === 0) {
    console.error(`Unknown skill upstream id: ${onlyId}`);
    process.exit(1);
  }

  console.log(isAuto ? '=== TỰ ĐỘNG KIỂM TRA & CẬP NHẬT SKILL TỪ GITHUB ===\n' : '=== ĐỒNG BỘ SKILL TỪ GITHUB UPSTREAM ===\n');
  const tmpBase = fs.mkdtempSync(path.join(os.tmpdir(), 'content-skills-sync-'));
  let syncedAny = false;

  try {
    for (const item of targets) {
      const localSha = lock.skillsUpstream?.[item.id]?.commit || '';
      const remote = getRemoteHead(item.gitUrl);
      if (!remote.ok) {
        console.log(`  SKIP ${item.id.padEnd(34)} không kết nối được GitHub — giữ bản local.`);
        continue;
      }
      if (!force && remote.sha === localSha) {
        if (!isAuto) console.log(`  OK   ${item.id.padEnd(34)} đã ở commit mới nhất (${remote.sha.slice(0, 7)}).`);
        continue;
      }
      console.log(`  NEW! ${item.id.padEnd(34)} (${localSha.slice(0, 7) || 'none'} -> ${remote.sha.slice(0, 7)})`);
      syncSkillRepo(item, tmpBase);
      syncedAny = true;
    }

    markChecked();
    if (syncedAny) fs.writeFileSync(lockPath, JSON.stringify(lock, null, 2) + '\n', 'utf8');
  } finally {
    fs.rmSync(tmpBase, { recursive: true, force: true });
  }

  const localCfgPath = path.join(suiteRoot, 'workspace.local.json');
  if (syncedAny && fs.existsSync(localCfgPath)) {
    const localCfg = JSON.parse(fs.readFileSync(localCfgPath, 'utf8'));
    const wsRoot = path.resolve(suiteRoot, localCfg.workspaceRoot || '.');
    const platforms = (localCfg.platforms || ['all']).join(',');
    console.log('\nĐang tự động nối lại bản skill mới cho các nền tảng AI...');
    spawnSync(process.execPath, [path.join(suiteRoot, 'install.mjs'), '--workspace', wsRoot, '--platform', platforms, '--relink'], {
      stdio: 'inherit',
    });
  }

  console.log(syncedAny ? '\nĐã tự động cập nhật xong các bản skill mới từ GitHub.' : '\nToàn bộ skill đã ở phiên bản mới nhất.');
  process.exit(0);
}

console.error(`Unknown command: ${command}. Use: sources | check | sync | auto`);
process.exit(1);
