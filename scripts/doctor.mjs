#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { applyBinPaths, findEditSuite, findPython } from './lib/paths.mjs';

applyBinPaths();

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const suiteRoot = path.resolve(__dirname, '..');
const config = JSON.parse(fs.readFileSync(path.join(suiteRoot, 'pipeline.config.json'), 'utf8'));
const localCfgPath = path.join(suiteRoot, 'workspace.local.json');
const localCfg = fs.existsSync(localCfgPath) ? JSON.parse(fs.readFileSync(localCfgPath, 'utf8')) : {};
const workspaceRoot = path.resolve(suiteRoot, localCfg.workspaceRoot || '.');

function checkCmd(cmd, args = ['--version']) {
  const res = spawnSync(cmd, args, { encoding: 'utf8', shell: true });
  if (res.status === 0) {
    const firstLine = (res.stdout || res.stderr || '').split(/\r?\n/)[0]?.trim();
    return { ok: true, info: firstLine };
  }
  return { ok: false, info: 'NOT FOUND' };
}

console.log('=== CONTENT CREATOR SUITE (HCT-ICE) — DOCTOR ===\n');
console.log(`Suite Root     : ${suiteRoot}`);
console.log(`Workspace Root : ${workspaceRoot}\n`);

let hasError = false;
console.log('[1] System Runtimes & CLI:');
for (const [cmd, args] of [['node', ['-v']], ['npm', ['-v']], ['git', ['--version']]]) {
  const r = checkCmd(cmd, args);
  const optional = cmd === 'git'; // chỉ cần để cập nhật skill từ GitHub
  console.log(`  ${r.ok ? 'OK  ' : optional ? 'WARN' : 'FAIL'} ${cmd.padEnd(8)} -> ${r.info}`);
  if (!r.ok && !optional) hasError = true;
}
const py = findPython();
console.log(`  ${py ? 'OK  ' : 'FAIL'} ${'python'.padEnd(8)} -> ${py ? `${py.version} (${py.cmd})` : 'NOT FOUND'}`);
if (!py) hasError = true;

console.log(`\n[2] Modular Skills Registry (${config.skillGroups.length} Groups):`);
let totalSkills = 0;
for (const group of config.skillGroups) {
  const dir = path.join(suiteRoot, group);
  const subs = fs.existsSync(dir)
    ? fs.readdirSync(dir, { withFileTypes: true }).filter((d) => d.isDirectory() && fs.existsSync(path.join(dir, d.name, 'SKILL.md')))
    : [];
  totalSkills += subs.length;
  console.log(`  ${subs.length > 0 ? 'OK  ' : 'FAIL'} ${group.padEnd(32)} (${subs.length} skills)`);
  if (subs.length === 0) hasError = true;
}
console.log(`  TOTAL SKILLS IN SUITE: ${totalSkills}`);

console.log('\n[3] HCT-ICE Core Engine & Templates:');
const engineChecks = [
  ['ICE CLI (engine/ice.py)', path.join(suiteRoot, 'engine', 'ice.py')],
  ['Templates (engine/templates)', path.join(suiteRoot, 'engine', 'templates', 'topic-guided.json')],
  ['GitHub Registry (sources.registry.json)', path.join(suiteRoot, 'sources.registry.json')],
  ['Upstream Lock (upstream.lock.json)', path.join(suiteRoot, 'upstream.lock.json')],
];
for (const [label, p] of engineChecks) {
  const ok = fs.existsSync(p);
  console.log(`  ${ok ? 'OK  ' : 'MISS'} ${label}`);
  if (!ok) hasError = true;
}

console.log('\n[4] Workspace & Platform Integration:');
const platformChecks = [
  ['AGENTS.md', path.join(workspaceRoot, 'AGENTS.md')],
  ['Antigravity / Codex (.agents/skills.json)', path.join(workspaceRoot, '.agents', 'skills.json')],
  ['Claude Code (.claude/skills)', path.join(workspaceRoot, '.claude', 'skills')],
  ['Cursor (.cursor/rules/content-pipeline.mdc)', path.join(workspaceRoot, '.cursor', 'rules', 'content-pipeline.mdc')],
  ['Local workspace config (workspace.local.json)', localCfgPath],
];
for (const [label, p] of platformChecks) {
  console.log(`  ${fs.existsSync(p) ? 'OK  ' : 'INFO'} ${label}`);
}
const claudeSkills = path.join(workspaceRoot, '.claude', 'skills');
const broken = fs.existsSync(claudeSkills) ? fs.readdirSync(claudeSkills).filter((n) => !fs.existsSync(path.join(claudeSkills, n, 'SKILL.md'))) : [];
if (broken.length) {
  console.log(`  FAIL Liên kết skill bị gãy: ${broken.join(', ')}`);
  hasError = true;
}
const privateDir = path.join(suiteRoot, 'private');
const privateFiles = fs.existsSync(privateDir) ? fs.readdirSync(privateDir, { recursive: true, withFileTypes: true }).filter((d) => d.isFile()).length : 0;
console.log(`  INFO Bản riêng (private/) -> ${privateFiles ? `có ${privateFiles} file, được đọc thay cho bản mẫu` : 'không có, đang dùng bản mẫu chung'}`);
const editSuite = findEditSuite();
console.log(`  ${editSuite ? 'OK  ' : 'INFO'} Bộ Edit (video-skills-suite) -> ${editSuite || 'chưa tìm thấy; cần khi bàn giao và tách lời video mẫu'}`);

console.log('\n' + (hasError ? 'STATUS: Một số mục cần kiểm tra lại. Chạy "node install.mjs" để sửa.' : 'STATUS: ALL READY FOR CONTENT CREATION!'));
process.exit(hasError ? 1 : 0);
