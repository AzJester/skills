#!/usr/bin/env node
// Get this computer ready to draw: install the pinned drawing tools, find a browser (or download one), check ffmpeg, and
// draw one small test picture. Run it once per computer or cloud workspace. Running it again only does what's missing.
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {CACHE, FFMPEG_HELP, findTools, hasFfmpeg, launchBrowser, PKG, SKILL} from './lib.mjs';

const ok = (text) => console.log(`ok    ${text}`);
const wrong = [];
const bad = (text) => (console.log(`FAIL  ${text}`), wrong.push(text));
const last = (text) => (text ?? '').trim().split('\n').slice(-6).join('\n      ');
const done = () => {
  console.log(wrong.length ? `\nNot ready yet: fix the ${wrong.length === 1 ? 'line' : 'lines'} marked FAIL, then run this again.` : '\nReady to draw.');
  process.exit(wrong.length ? 1 : 0);
};

const major = Number(process.versions.node.split('.')[0]);
if (major < 18) {
  bad(`Node ${process.versions.node} is too old. This needs Node 18 or newer: https://nodejs.org`);
  done();
}
ok(`Node ${process.versions.node}`);

// ffmpeg writes the video files. Stills work without it
if (hasFfmpeg()) ok('ffmpeg');
else bad(`ffmpeg is missing, so there can be stills but no video. ${FFMPEG_HELP}`);

// three.js, esbuild and Playwright, at the exact versions in package-lock.json, checked against its fingerprints.
// Their own install scripts aren't needed, so they don't get to run
if (!findTools()) {
  console.log('...   installing the drawing tools (about 50 MB, once)');
  try {
    fs.mkdirSync(CACHE, {recursive: true});
    for (const f of ['package.json', 'package-lock.json']) fs.copyFileSync(path.join(SKILL, f), path.join(CACHE, f));
  } catch (e) {
    bad(`can't write to ${CACHE} (${e.code}). Set SKETCH_TO_3D_CACHE to a folder you can write to`);
    done();
  }
  const windows = process.platform === 'win32'; // npm is a script there, and needs a shell to start
  const r = spawnSync(windows ? 'npm.cmd' : 'npm', ['ci', '--ignore-scripts', '--no-audit', '--no-fund'], {cwd: CACHE, encoding: 'utf8', shell: windows});
  if (r.status !== 0 || !findTools()) {
    bad(`npm couldn't install the drawing tools. They come from registry.npmjs.org, so this computer needs to reach it.\n      ${last(r.stderr) || r.error?.message || ''}`);
    done();
  }
}
const at = findTools();
ok(`drawing tools: ${Object.entries(PKG.dependencies).map(([n, v]) => `${n} ${v}`).join(', ')} (in ${at})`);

// a Chromium browser does the drawing. Chrome or Edge will do; otherwise Playwright downloads its own
const open = async () => {
  const b = await launchBrowser();
  const version = b.version();
  await b.close();
  return version;
};
let version;
try {
  version = await open();
} catch (e) {
  if (!e.noBrowser) throw e;
  console.log('...   no browser found: downloading one (about 110 MB, once)');
  const env = {...process.env};
  delete env.PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD;
  const r = spawnSync(process.execPath, [path.join(at, 'node_modules', 'playwright', 'cli.js'), 'install', 'chromium', '--only-shell'], {env, encoding: 'utf8'});
  try {
    version = await open();
  } catch (again) {
    bad(`no browser to draw in. Install Chrome or Edge, or set SKETCH_TO_3D_BROWSER to one.\n      ${last(r.status === 0 ? again.message : r.stderr || r.stdout)}`);
    done();
  }
}
ok(`browser: Chromium ${version}`);

// the whole chain once, on a small picture of the sample lamp
const out = fs.mkdtempSync(path.join(os.tmpdir(), 'sketch-to-3d-test-'));
const t = spawnSync(process.execPath, [path.join(SKILL, 'scripts', 'render.mjs'), '--code', path.join(SKILL, 'assets', 'lamp.js'), '--out', out, '--only', 'stills', '--size', '540x540', '--fit', '1.1'], {encoding: 'utf8'});
if (t.status === 0 && !/^FAIL/m.test(t.stdout)) ok('test drawing');
else bad(`the test drawing didn't come out.\n      ${last(t.stderr || t.stdout)}`);
fs.rmSync(out, {recursive: true, force: true});
done();
