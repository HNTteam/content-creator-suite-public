#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { sync } from './lib/secure-sync.mjs';
import {applyBinPaths} from './lib/paths.mjs';
applyBinPaths();
const suiteRoot=fileURLToPath(new URL('../',import.meta.url));
const readJson=f=>JSON.parse(fs.readFileSync(path.join(suiteRoot,f),'utf8').replace(/^\uFEFF/,''));
const registry=readJson('sources.registry.json');
const lock=readJson('upstream.lock.json');
const [command='check',...rest]=process.argv.slice(2);
const hasFlag=flag=>rest.includes(flag);
if (command === 'sources') {
  console.log('=== GITHUB REPOSITORIES IN CONTENT CREATOR SUITE ===\n');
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


if (['auto','sync','check'].includes(command)) {
  try {await sync(command,rest)}
  catch(e){console.error('DỪNG:',e.message); process.exitCode=1}
  
} else {console.error('Dùng sources, check, sync hoặc auto'); process.exit(1);}
