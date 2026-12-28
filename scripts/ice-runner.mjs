#!/usr/bin/env node
/**
 * HCT-ICE CLI Runner with Automatic GitHub Skill Sync
 *
 * Automatically checks GitHub upstream skills (with 60-minute cooldown, offline-safe)
 * before delegating to engine/ice.py. Pass --offline to skip the update check.
 */
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { applyBinPaths, ensureWired, findEditSuite, findPython, suiteRoot } from './lib/paths.mjs';

const rawArgs = process.argv.slice(2);

ensureWired();
applyBinPaths();

const offline = rawArgs.includes('--offline') || rawArgs.includes('--no-sync');
const iceArgs = rawArgs.filter((a) => a !== '--offline' && a !== '--no-sync');

if (!offline) {
  spawnSync(process.execPath, [path.join(suiteRoot, 'scripts', 'sync-upstream.mjs'), 'auto', '--cooldown-min', '60'], {
    stdio: 'inherit',
  });
}

// Default --root to ./ice-workspace if user did not specify --root and is not asking for --help
const hasRoot = iceArgs.includes('--root');
const isHelp = iceArgs.length === 0 || iceArgs.includes('--help') || iceArgs.includes('-h');
const finalArgs = [path.join(suiteRoot, 'engine', 'ice.py')];
if (!hasRoot && !isHelp) {
  finalArgs.push('--root', path.join(suiteRoot, 'ice-workspace'));
}
finalArgs.push(...iceArgs);

const py = findPython();
if (!py) {
  console.error('Lỗi: Không tìm thấy Python 3.9+. Chạy "node install.mjs" để tự cài.');
  process.exit(1);
}

const editSuite = findEditSuite();
const res = spawnSync(py.cmd, [...py.prefix, ...finalArgs], {
  stdio: 'inherit',
  env: { ...process.env, PYTHONUTF8: '1', ...(editSuite ? { VIDEO_SKILLS_SUITE: editSuite } : {}) },
});
process.exit(res.status ?? 1);
