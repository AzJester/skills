// Shared helpers: where the drawing tools are, which browser to draw in, the options both scripts take, a small local
// server for one page, and packing a page's code (three.js included) into one file.
import {spawn, spawnSync} from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import {createRequire} from 'node:module';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

export const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const PKG = JSON.parse(fs.readFileSync(path.join(SKILL, 'package.json'), 'utf8'));

/** stop with a plain message instead of a stack trace */
export function fail(message) {
  console.error(`stopped: ${message}`);
  process.exit(1);
}

// ------------------------------------------------------------ the drawing tools (three.js, esbuild, Playwright)

// They live in the user's cache folder rather than in the skill: Claude's cloud can keep saved skills read-only, and
// saving a new version of the skill would wipe them. A node_modules in the skill folder is used if its versions match
export const CACHE = path.join(process.env.SKETCH_TO_3D_CACHE || path.join(os.homedir(), '.cache', 'sketch-to-3d'), PKG.version);
const installed = (dir) =>
  Object.entries(PKG.dependencies).every(([name, version]) => {
    try {
      return JSON.parse(fs.readFileSync(path.join(dir, 'node_modules', name, 'package.json'), 'utf8')).version === version;
    } catch {
      return false;
    }
  });
export const findTools = () => [SKILL, CACHE].find(installed) ?? null;
/** the folder that holds node_modules, or stop and say how to get it */
export function tools() {
  const dir = findTools();
  if (!dir) fail(`the drawing tools aren't installed on this computer yet. Run this once, then try again:\n  node "${path.join(SKILL, 'scripts', 'setup.mjs')}"`);
  return dir;
}
const requireTool = (name) => createRequire(path.join(tools(), 'package.json'))(name);

/** pack an entry module (given as text) into one ES module; three always comes from the skill's own copy */
export async function bundle(contents, {minify = false, outfile} = {}) {
  const dir = tools();
  const oneThree = {
    // an object from an existing project may bring its own three.js: two copies in one page don't mix
    name: 'one-three',
    setup(b) {
      b.onResolve({filter: /^three($|\/)/}, (a) => (a.pluginData === 'own' ? undefined : b.resolve(a.path, {kind: a.kind, resolveDir: dir, pluginData: 'own'})));
    },
  };
  try {
    const r = await requireTool('esbuild').build({
      stdin: {contents, resolveDir: SKILL, sourcefile: 'entry.js'},
      absWorkingDir: SKILL,
      bundle: true,
      format: 'esm',
      target: 'es2022',
      minify,
      write: !!outfile,
      outfile,
      nodePaths: [path.join(dir, 'node_modules')],
      plugins: [oneThree],
      logLevel: 'silent',
    });
    return outfile ?? r.outputFiles[0].text;
  } catch (e) {
    const first = e.errors?.[0];
    if (!first) throw e;
    const at = first.location ? `${first.location.file}, line ${first.location.line}: ` : '';
    return fail(`the object's code has a mistake. ${at}${first.text}`);
  }
}

// ------------------------------------------------------------ the browser it draws in

const firstLine = (e) => String(e.message ?? e).split('\n')[0];

/** browsers this computer may already have, likeliest first */
export function systemBrowsers() {
  const {env, platform} = process;
  const home = os.homedir();
  const found = [env.CHROME_PATH, env.CHROME_BIN, env.PUPPETEER_EXECUTABLE_PATH];
  if (platform === 'darwin') {
    for (const name of ['Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser'])
      for (const apps of ['/Applications', path.join(home, 'Applications')]) found.push(path.join(apps, `${name}.app`, 'Contents', 'MacOS', name));
  } else if (platform === 'win32') {
    for (const file of ['Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe', 'Chromium/Application/chrome.exe'])
      for (const base of [env.PROGRAMFILES, env['PROGRAMFILES(X86)'], env.LOCALAPPDATA]) if (base) found.push(path.join(base, ...file.split('/')));
  } else {
    for (const name of ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'microsoft-edge-stable'])
      for (const dir of (env.PATH ?? '').split(path.delimiter)) if (dir) found.push(path.join(dir, name));
  }
  // any browser another Playwright version downloaded, newest first
  const caches = [env.PLAYWRIGHT_BROWSERS_PATH, path.join(home, '.cache', 'ms-playwright'), path.join(home, 'Library', 'Caches', 'ms-playwright'), env.LOCALAPPDATA && path.join(env.LOCALAPPDATA, 'ms-playwright')];
  const inside = [
    'chrome-linux64/chrome', 'chrome-linux/chrome', 'chrome-headless-shell-linux64/chrome-headless-shell', 'chrome-linux/headless_shell',
    'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-mac-x64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-mac/Chromium.app/Contents/MacOS/Chromium',
    'chrome-win64/chrome.exe', 'chrome-win/chrome.exe',
  ];
  for (const cache of caches) {
    if (!cache || !fs.existsSync(cache)) continue;
    const revisions = fs.readdirSync(cache).filter((d) => /^chromium(_headless_shell)?-\d+$/.test(d)).sort((a, b) => Number(b.split('-')[1]) - Number(a.split('-')[1]));
    for (const d of revisions) for (const f of inside) found.push(path.join(cache, d, ...f.split('/')));
  }
  return [...new Set(found.filter((f) => f && fs.existsSync(f)))];
}

const FLAGS = [
  ...(process.platform === 'darwin' ? ['--use-angle=metal'] : []),
  '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-webgl',
  '--enable-unsafe-swiftshader', // lets newer Chromes draw 3D without a graphics card; the only page it opens is ours
];
let works; // the browser that opened, so the next ones go straight to it
/** open a browser: SKETCH_TO_3D_BROWSER if set, else Playwright's own, else one that's already on the computer */
export async function launchBrowser() {
  const {chromium} = requireTool('playwright');
  const chosen = process.env.SKETCH_TO_3D_BROWSER;
  const tries = works !== undefined ? [works] : chosen ? [chosen] : [null, ...systemBrowsers()];
  const why = [];
  for (const exe of tries) {
    try {
      const browser = await chromium.launch({args: FLAGS, ...(exe ? {executablePath: exe} : {})});
      works = exe;
      return browser;
    } catch (e) {
      why.push(`  ${exe ?? "Playwright's own"}: ${firstLine(e)}`);
    }
  }
  const err = new Error(`no browser would open. Run setup, which downloads one:\n  node "${path.join(SKILL, 'scripts', 'setup.mjs')}"\nTried:\n${why.join('\n')}`);
  err.noBrowser = true;
  throw err;
}

// ------------------------------------------------------------ a local server for one page

/** the file at `rel` inside `dir`, or null if that would step outside it */
export function within(dir, rel) {
  const file = path.resolve(dir, rel);
  return file.startsWith(path.resolve(dir) + path.sep) ? file : null;
}

/** serve a page's code, the model's folder and three's decoders to this computer only; nothing else can be read */
export async function serve({js, modelDir}) {
  const decoders = path.join(tools(), 'node_modules', 'three', 'examples', 'jsm', 'libs');
  const served = new Set(); // the model's files the page has read
  const decoded = new Set(); // and the decoders it needed
  const server = http.createServer((req, res) => {
    let u;
    try {
      u = decodeURIComponent(req.url.split('?')[0]);
    } catch {
      u = '';
    }
    if (u === '/') return res.writeHead(200, {'content-type': 'text/html'}), res.end('<!doctype html><html><head><link rel="icon" href="data:,"></head><body><script type="module" src="/app.js"></script></body></html>');
    if (u === '/app.js') return res.writeHead(200, {'content-type': 'text/javascript'}), res.end(js);
    const file = u.startsWith('/model/') && modelDir ? within(modelDir, u.slice(7)) : u.startsWith('/decoders/') ? within(decoders, u.slice(10)) : null;
    if (!file || !fs.statSync(file, {throwIfNoEntry: false})?.isFile()) return res.writeHead(404), res.end();
    if (u.startsWith('/model/')) served.add(file);
    else decoded.add(u.slice(10));
    const type = {'.js': 'text/javascript', '.wasm': 'application/wasm'}[path.extname(file)] ?? 'application/octet-stream';
    res.writeHead(200, {'content-type': type});
    fs.createReadStream(file).pipe(res);
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  return {url: `http://127.0.0.1:${server.address().port}/`, served, decoded, close: () => (server.closeAllConnections?.(), server.close())};
}

// ------------------------------------------------------------ ffmpeg

export const hasFfmpeg = () => spawnSync('ffmpeg', ['-version'], {stdio: 'ignore'}).status === 0;
export const FFMPEG_HELP = {
  darwin: 'On a Mac: brew install ffmpeg',
  win32: 'On Windows: winget install Gyan.FFmpeg, then open a new terminal',
  linux: 'On Linux: sudo apt install ffmpeg (or your system\'s own package tool)',
}[process.platform] ?? 'Get it from https://ffmpeg.org/download.html';
/** can this copy of ffmpeg write with this encoder? */
export const canEncode = (name) => new RegExp(`\\s${name}\\s`).test(spawnSync('ffmpeg', ['-hide_banner', '-encoders'], {encoding: 'utf8'}).stdout ?? '');
/** run ffmpeg, and stop with its own last words if it can't do the job */
export async function ffmpeg(args, cwd) {
  const p = spawn('ffmpeg', ['-v', 'error', '-nostdin', '-y', ...args], {cwd, stdio: ['ignore', 'ignore', 'pipe']});
  let said = '';
  p.stderr.on('data', (d) => (said = (said + d).slice(-2000)));
  const code = await new Promise((r) => (p.on('error', () => r(-1)), p.on('close', r)));
  if (code !== 0) fail(`ffmpeg couldn't write the file.\n${said.trim() || FFMPEG_HELP}`);
}

// ------------------------------------------------------------ options

const PALETTES = ['whitePaper', 'redSheet', 'pencil', 'blueprint'];
const num = (v) => (v.trim() !== '' && Number.isFinite(Number(v)) ? Number(v) : undefined);
const color = (v) => (/^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.test(v) ? `#${v.replace('#', '')}` : undefined);
const names = (v) => v.split(',').map((s) => s.trim()).filter(Boolean);
export const oneOf = (...list) => ({read: (v) => list.find((x) => x.toLowerCase() === v.toLowerCase()), needs: `one of: ${list.join(', ')}`});
const KINDS = {
  number: {read: num, needs: 'a number'},
  numbers: {read: (v) => (names(v).every((s) => num(s) !== undefined) && names(v).length ? names(v).map(Number) : undefined), needs: 'numbers with commas, like 1,2.5'},
  point: {read: (v) => (names(v).length === 3 && names(v).every((s) => num(s) !== undefined) ? names(v).map(Number) : undefined), needs: 'three numbers, like 0,-0.12,0'},
  size: {read: (v) => (/^\d+x\d+$/i.test(v) && v.toLowerCase().split('x').every((n) => n >= 64 && n <= 8192) ? v.toLowerCase().split('x').map(Number) : undefined), needs: 'a size like 1080x1080, each side from 64 to 8192'},
  color: {read: color, needs: "a color in quotes, like '#1F4FA8'"},
  names: {read: names, needs: 'names with commas'},
  tones: {
    read: (v) => {
      const pairs = names(v).map((s) => [s.slice(0, s.lastIndexOf('=')).trim(), s.slice(s.lastIndexOf('=') + 1).trim()]);
      return pairs.length && pairs.every(([k, t]) => k && ['skip', 'dark', 'mid', 'light'].includes(t)) ? Object.fromEntries(pairs) : undefined;
    },
    needs: 'material=tone, where tone is skip, dark, mid or light',
  },
  text: {read: (v) => v, needs: 'some text'},
  flag: null,
};
// what both scripts understand. Both spellings of color work
const LOOKS = {
  code: 'text', out: 'text', size: 'size', look: oneOf('marker', 'classic'), pal: oneOf(...PALETTES), ink: 'color', paper: 'color', studio: 'color',
  hold: 'number', stop: oneOf('sketch', 'color', 'colour'), az: 'number', el: 'number', rot: 'number', rotX: 'number', fit: 'number', turn: 'number',
  aim: 'point', drop: 'names', tone: 'tones', 'no-color': 'flag', 'no-colour': 'flag', 'no-circles': 'flag', help: 'flag',
};

/** read the command line. Anything misspelled or malformed stops here, before minutes of drawing the wrong thing */
export function readOptions(extra, usage) {
  const spec = {...LOOKS, ...extra};
  const o = {};
  const rest = [];
  const argv = process.argv.slice(2);
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) {
      rest.push(a);
      continue;
    }
    const cut = a.indexOf('=');
    const key = a.slice(2, cut === -1 ? undefined : cut);
    const kind = Object.hasOwn(spec, key) ? (typeof spec[key] === 'string' ? KINDS[spec[key]] : spec[key]) : undefined;
    if (kind === undefined) fail(`there's no option --${key}. The options are: ${Object.keys(spec).filter((k) => k !== 'no-colour').map((k) => `--${k}`).join(' ')}`);
    if (kind === null) {
      o[key] = true;
      continue;
    }
    const v = cut === -1 ? argv[++i] : a.slice(cut + 1);
    const value = v === undefined || (cut === -1 && v.startsWith('--')) ? undefined : kind.read(v);
    if (value === undefined) fail(`--${key} needs ${kind.needs}${v === undefined ? '' : `, not "${v}"`}`);
    o[key] = value;
  }
  if (o.help) {
    console.log(usage);
    process.exit(0);
  }
  if (rest.length > 1) fail(`one model at a time, please: ${rest.join(', ')}. If a file name has spaces, put it in quotes`);
  if (!rest.length && !o.code) fail(`which model?\n${usage}`);
  if (rest.length && o.code) fail('give a model file or --code, not both');
  if (o.stop?.startsWith('colo') && (o['no-color'] || o['no-colour'])) fail("--stop color and --no-color can't go together");
  if (o.fit !== undefined && o.fit <= 0) fail('--fit needs a number above 0');
  if (o.hold !== undefined && (o.hold < 0 || o.hold > 60)) fail('--hold needs 0 to 60 seconds');
  const file = path.resolve(o.code ?? rest[0]);
  if (!fs.statSync(file, {throwIfNoEntry: false})?.isFile()) fail(`can't find ${o.code ?? rest[0]}`);
  if (!o.code) checkType(file);
  return {o, file, name: path.basename(file).replace(/\.[^.]+$/, ''), argv};
}

const OPENS = ['glb', 'gltf', 'obj', 'fbx', 'stl', 'ply', 'usdz', 'usda', 'usdc', 'usd', '3mf', 'dae'];
function checkType(file) {
  const ext = path.extname(file).slice(1).toLowerCase();
  if (OPENS.includes(ext)) {
    const {size} = fs.statSync(file);
    if (!size) fail(`${path.basename(file)} is empty`);
    if (ext === 'glb') {
      // a GLB says its own length up front, so a download that was cut short shows
      const head = Buffer.alloc(12);
      const f = fs.openSync(file, 'r');
      fs.readSync(f, head, 0, 12, 0);
      fs.closeSync(f);
      if (head.toString('latin1', 0, 4) !== 'glTF') fail(`${path.basename(file)} isn't really a GLB file`);
      if (head.readUInt32LE(8) > size) fail(`${path.basename(file)} is cut short (${size} of ${head.readUInt32LE(8)} bytes). Download or export it again`);
    }
    return;
  }
  if (['step', 'stp', 'iges', 'igs', 'brep', 'sldprt', 'sldasm', 'ipt', 'iam', 'f3d', 'x_t', 'x_b', 'sat', 'blend', 'max', 'ma', 'mb', 'c4d', 'skp', 'dwg', 'dxf', '3dm'].includes(ext))
    fail(`.${ext} is a design file, not a mesh. Export it as GLB, STL or OBJ first (references/objects.md shows how for STEP)`);
  if (['js', 'mjs'].includes(ext)) fail(`for an object built in code, use --code ${path.basename(file)}`);
  fail(`can't open .${ext}. These work: ${OPENS.join(', ')}`);
}

/** the drawing options the engine takes, from the command line's */
export function lookFrom(o) {
  const l = {
    look: o.look, pal: o.pal, studio: o.studio, hold: o.hold, stopAt: o.stop === 'color' ? 'colour' : o.stop, az: o.az, el: o.el, rot: o.rot, rotX: o.rotX, fit: o.fit, turn: o.turn,
    look3: o.aim, colour: o['no-color'] || o['no-colour'] ? false : undefined, circles: o['no-circles'] ? false : undefined, drop: o.drop, tone: o.tone, ink: o.ink, paperColor: o.paper,
  };
  for (const k of Object.keys(l)) if (l[k] === undefined) delete l[k];
  return l;
}
