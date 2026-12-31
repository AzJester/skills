#!/usr/bin/env node
// Pack the live draw-on into a folder you drop into a website.
//   node web.mjs <model file | --code module.js> --out <dir> [--play view|load|scroll|pin|hover|click] [--end hold|loop|spin] [look options as render.mjs]
// Writes <out>/sketch-to-3d/ (the folder for the site: sketch-player.js with three.js inside, the model and the files it
// needs, decoders/ only if the model needs them, a poster) and, beside it, index.html (a preview with everything packed
// inside, so it opens anywhere), snippet.html (code to paste) and report.json.
import {spawnSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle, fail, ffmpeg, hasFfmpeg, lookFrom, oneOf, readOptions, SKILL, tools, within} from './lib.mjs';

const USAGE = `usage: web.mjs <model file | --code module.js> --out <dir> [options]
  --play view|load|scroll|pin|hover|click   how it plays (default view: when it scrolls into view)
  --end hold|loop|spin                      how it ends (spin: drag turns it)
  --drag                                    dragging turns it at any stage
  --size 1080x1080                          the element's shape in the page
  --base /sketch-to-3d/                     where the folder will live on the site
  --alt 'text'                              describes the poster picture
  --id name                                 the element's id
and the look options of render.mjs: --look --pal --ink --paper --az --el --rot --rotX --fit --aim --turn --no-color
  --no-circles --drop --tone --stop --studio --hold`;
const {o: given, file: src, name, argv} = readOptions({play: oneOf('view', 'load', 'scroll', 'pin', 'hover', 'click'), end: oneOf('hold', 'loop', 'spin'), base: 'text', alt: 'text', id: 'text', drag: 'flag'}, USAGE);

const top = path.resolve(given.out ?? 'sketch-web');
const out = path.join(top, 'sketch-to-3d'); // only this folder goes on the site
const clean = (t) => t.replace(/[^A-Za-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '') || 'model'; // names that are safe in a web address
const file = clean(path.basename(src));
const id = given.id ?? `sketch-${clean(name)}`;
if (!/^[A-Za-z][\w.-]*$/.test(id)) fail('--id needs a letter first, then letters, digits, dashes or dots');
// where the folder will live on the site; an address from the site's root works from any page
const base = (given.base ?? '/sketch-to-3d/').replace(/\/?$/, '/');
if (!/^[\w./:~%-]+$/.test(base)) fail("--base needs a plain web address or path, like /sketch-to-3d/ or https://cdn.example.com/sketch-to-3d/");
const [pw, ph] = given.size ?? [1080, 1080]; // the shape of the element in the page
const PAPER = {whitePaper: '#FAFAF8', redSheet: '#D9261C', pencil: '#F3F0E8', blueprint: '#1f4fa8'};
const look = lookFrom(given);
look.studio ??= given.paper ?? PAPER[given.pal ?? 'whitePaper']; // the render sits on the paper color, so it blends into the page
tools();
try {
  fs.mkdirSync(out, {recursive: true});
  fs.accessSync(out, fs.constants.W_OK);
} catch (e) {
  fail(`can't write in ${top} (${e.code}). Choose another folder with --out`);
}

// 1. draw the stills first: they give the poster and the checks, and show which files the model really uses
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'sketch-to-3d-web-'));
const webOnly = ['--out', '--play', '--end', '--id', '--alt', '--base', '--size', '--studio'];
const passOn = argv.filter((a, i) => a !== '--drag' && !webOnly.some((k) => a === k || a.startsWith(`${k}=`)) && !webOnly.includes(argv[i - 1]));
const r = spawnSync(process.execPath, [path.join(SKILL, 'scripts', 'render.mjs'), ...passOn, '--out', tmp, '--studio', look.studio, '--size', `${pw}x${ph}`, '--only', 'stills'], {encoding: 'utf8'});
if (r.status !== 0) {
  fs.rmSync(tmp, {recursive: true, force: true});
  console.error((r.stderr || r.stdout).trim());
  process.exit(1);
}
const report = JSON.parse(fs.readFileSync(path.join(tmp, 'report.json'), 'utf8'));
// the poster, shown if the browser can't show 3D: the picture the draw-on ends on
const ends = path.join(tmp, 'stills', `${look.stopAt === 'sketch' ? 'sketch' : look.stopAt === 'colour' ? 'color' : 'real'}.png`);
let poster = 'poster.jpg';
if (hasFfmpeg()) await ffmpeg(['-i', ends, '-q:v', '3', path.join(out, poster)]);
else fs.copyFileSync(ends, path.join(out, (poster = 'poster.png')));
fs.rmSync(tmp, {recursive: true, force: true});

const o = {
  ...(given.code ? {} : {model: file}), poster, alt: given.alt, play: given.play ?? 'view', end: given.end ?? 'hold', ...look, drag: given.drag,
};
for (const k of Object.keys(o)) if (o[k] === undefined) delete o[k];

// 2. the player, three.js included, in one file. An object built in code is baked in
const player = JSON.stringify(path.join(SKILL, 'engine', 'player.js'));
const entry = given.code
  ? `import {mount as m} from ${player};\nimport build from ${JSON.stringify(src)};\nexport const mount = (el, o = {}) => m(el, {...o, object: typeof build === 'function' ? build : () => build});\n`
  : `export {mount} from ${player};\n`;
await bundle(entry, {minify: true, outfile: path.join(out, 'sketch-player.js')});

// 3. the model, the files it asked for while it was drawn (textures, an OBJ's colors), and the decoders if it's compressed
const copied = [];
const libs = path.join(tools(), 'node_modules', 'three', 'examples', 'jsm', 'libs');
for (const [from, rel, to] of [
  ...(report.model.files ?? []).map((f) => [path.dirname(src), f, f === path.basename(src) ? file : f]),
  ...(report.model.decoders ?? []).map((f) => [libs, f, `decoders/${f}`]),
]) {
  const a = within(from, rel);
  const b = within(out, to);
  if (!a || !b) continue; // a model can't reach outside its own folder
  fs.mkdirSync(path.dirname(b), {recursive: true});
  fs.copyFileSync(a, b);
  copied.push(b);
}
// the same player, for the preview page: there it can't be a file of its own, so it leaves its one function on the window
const inPage = (await bundle(given.code ? entry.replace('export const mount', 'window.sketchMount') : `import {mount} from ${player};\nwindow.sketchMount = mount;\n`, {minify: true})).replace(/<\/script/gi, '<\\/script').replace(/<!--/g, '<\\!--');
const base64 = (f) => fs.readFileSync(f).toString('base64');
const packed = Object.fromEntries(copied.map((f) => [path.relative(out, f).split(path.sep).join('/'), base64(f)]));
const posterData = `data:image/${poster.endsWith('png') ? 'png' : 'jpeg'};base64,${base64(path.join(out, poster))}`;

// 4. the code to paste, and a preview page
const ratio = `${pw} / ${ph}`;
const json = (x) => JSON.stringify(x).replace(/</g, '\\u003c').replace(/>/g, '\\u003e'); // safe inside a page's script and comments

// the paste-in code for one way of playing. pin needs a tall track around a sticky element
const codeFor = (opts, elId, src) => {
  const call = json(opts);
  const box = opts.play === 'pin'
    ? `<section data-sketch-track style="height: 300vh;">\n  <div id="${elId}" style="position: sticky; top: 0; height: 100vh;"></div>\n</section>`
    : `<div id="${elId}" style="width: 100%; aspect-ratio: ${ratio};"></div>`;
  return `${box}\n<script type="module">\n  import {mount} from '${src}sketch-player.js';\n  mount(document.getElementById('${elId}'), ${call});\n</script>`;
};
const call = json(o);
const snippet = `<!-- sketch-to-3d. Put the "sketch-to-3d" folder on your site at ${base} then paste this where it should appear. -->
${codeFor(o, id, base)}

<!-- React / Next.js: put the folder in public${base} and use this client component.
'use client';
import {useEffect, useRef} from 'react';
export function Sketch() {
  const el = useRef(null);
  useEffect(() => {
    let player;
    let cancelled = false;
    import(/* webpackIgnore: true */ '${base}sketch-player.js').then(async ({mount}) => {
      const p = await mount(el.current, ${call});
      if (cancelled) p?.destroy();
      else player = p;
    });
    return () => {
      cancelled = true;
      player?.destroy();
    };
  }, []);
  return <div ref={el} style={{width: '100%', aspectRatio: '${ratio}'}} />;
}
-->
`;
fs.writeFileSync(path.join(top, 'snippet.html'), snippet);

// the preview: one tab per way of playing, each with its own paste-in code
const any = {...o};
delete any.play;
delete any.end;
const modes = [
  {key: 'hero', title: 'Hero', note: 'Sits at the top of the page and draws itself on when the page opens. Drag to turn it at any time.', opts: {...any, play: 'load', end: 'spin'}},
  {key: 'pin', title: 'Pinned scroll', note: 'Stays in place while you scroll; scrolling draws it on, and scrolling back rewinds it. Drag to turn it.', opts: {...any, play: 'pin', end: 'spin'}},
  {key: 'scroll', title: 'Scroll into place', note: 'Draws on as it comes up the page; finished when it reaches the middle of the screen.', opts: {...any, play: 'scroll', end: 'spin'}},
  {key: 'sketch', title: 'Sketch only', note: 'Draws on and stops on the finished sketch. Drag to turn the sketch itself: it is live 3D, not a video.', opts: {...any, colour: false, stopAt: 'sketch', play: 'load', end: 'spin'}},
  {key: 'hover', title: 'Hover', note: 'Draws on while the pointer is over it, rewinds when it leaves.', opts: {...any, play: 'hover', end: 'hold'}},
];
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const panel = (m) => {
  const elId = `${id}-${m.key}`;
  const stage = m.key === 'pin'
    ? `<p class="hint">Scroll down ↓</p><section data-sketch-track style="height: 300vh;"><div id="${elId}" class="pinned"></div></section><p class="hint">That's the end of the track.</p>`
    : m.key === 'scroll'
      ? `<div class="gap">Scroll down ↓</div><div id="${elId}" class="obj"></div><div class="gap"></div>`
      : `<div id="${elId}" class="obj"></div>`;
  return `<section class="panel" data-tab="${m.key}" hidden>
  <p class="note">${m.note}${m.key === 'hero' || m.key === 'sketch' ? ' <button data-replay>Replay</button>' : ''}</p>
  ${stage}
  <details><summary>Code for this version</summary><pre>${esc(`<!-- put the sketch-to-3d folder on your site at ${base} -->\n` + codeFor(m.opts, elId, base))}</pre></details>
</section>`;
};
fs.writeFileSync(
  path.join(top, 'index.html'),
  `<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(name)}: sketch-to-3d preview</title>
<style>
  body{margin:0;font:14px/1.5 system-ui,sans-serif;background:#fafaf8;color:#222}
  nav{position:sticky;top:0;z-index:5;display:flex;gap:4px;padding:10px 16px;background:#fafaf8ee;backdrop-filter:blur(6px);border-bottom:1px solid #e6e4df;overflow-x:auto}
  nav button{font:inherit;padding:6px 12px;border:1px solid #d9d6cf;border-radius:999px;background:#fff;cursor:pointer;white-space:nowrap}
  nav button[aria-selected=true]{background:#222;color:#fff;border-color:#222}
  .panel{max-width:760px;margin:0 auto;padding:16px}
  .note{color:#555;margin:0 0 12px} .note button{font:inherit;margin-left:8px;padding:2px 10px;border:1px solid #ccc;border-radius:6px;background:#fff;cursor:pointer}
  .obj{width:100%;aspect-ratio:${ratio};max-height:78vh}
  .pinned{position:sticky;top:52px;height:calc(100vh - 60px)}
  .gap{height:80vh;display:grid;place-items:center;color:#999}
  .hint{color:#999;text-align:center}
  details{margin:16px 0 40px} pre{white-space:pre-wrap;background:#fff;border:1px solid #e6e4df;border-radius:8px;padding:12px;font-size:12px}
</style></head>
<body>
<nav role="tablist">${modes.map((m) => `<button role="tab" data-tab="${m.key}">${m.title}</button>`).join('')}</nav>
${modes.map(panel).join('\n')}
<script type="module">${inPage}</script>
<script type="module">
  // the model travels inside this page (as text, turned back into files here), so it opens from a disk, a phone or a chat.
  // On your site the player loads it from the sketch-to-3d folder instead: see "Code for this version"
  const packed = ${json(packed)};
  const type = (n) => ({png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp'})[n.split('.').pop().toLowerCase()] ?? 'application/octet-stream';
  const files = Object.fromEntries(Object.entries(packed).map(([n, t]) => [n, URL.createObjectURL(new Blob([Uint8Array.from(atob(t), (c) => c.charCodeAt(0))], {type: type(n)}))]));
  const inside = {${given.code ? '' : 'files, '}poster: ${JSON.stringify(posterData)}};
  const modes = ${json(Object.fromEntries(modes.map((m) => [m.key, m.opts])))};
  const players = {};
  const show = async (key) => {
    document.querySelectorAll('nav button').forEach((b) => b.setAttribute('aria-selected', b.dataset.tab === key));
    document.querySelectorAll('.panel').forEach((p) => (p.hidden = p.dataset.tab !== key));
    scrollTo(0, 0);
    history.replaceState(null, '', '#' + key);
    // each version starts when its tab is first opened, so the hero plays from the start
    if (!players[key]) players[key] = window.sketchMount(document.getElementById('${id}-' + key), {...modes[key], ...inside});
    else (await players[key])?.replay?.();
  };
  document.querySelectorAll('nav button').forEach((b) => b.addEventListener('click', () => show(b.dataset.tab)));
  document.querySelectorAll('[data-replay]').forEach((b) => b.addEventListener('click', async () => (await players[b.closest('.panel').dataset.tab])?.replay()));
  show(location.hash.slice(1) in modes ? location.hash.slice(1) : ${JSON.stringify({load: 'hero', pin: 'pin', scroll: 'scroll', view: 'hero', hover: 'hover', click: 'hero'}[o.play] ?? 'hero')});
  window.PLAYERS = players;
</script></body></html>
`,
);
const total = [path.join(out, 'sketch-player.js'), path.join(out, poster), ...copied].reduce((s, f) => s + fs.statSync(f).size, 0);
const modelMB = copied.filter((f) => !f.startsWith(path.join(out, 'decoders'))).reduce((s, f) => s + fs.statSync(f).size, 0) / 1e6;
const checks = [
  ...(report.checks ?? []),
  {check: 'model small enough for a page', pass: modelMB < 8, detail: `${modelMB.toFixed(1)} MB (aim under 8 MB; compress textures or simplify if larger)`},
];
fs.writeFileSync(path.join(top, 'report.json'), JSON.stringify({...report, web: {play: o.play, end: o.end, base, siteFolderMB: +(total / 1e6).toFixed(2)}, checks}, null, 2));
console.log(`site folder → ${out} (${(total / 1e6).toFixed(1)} MB); preview, snippet and report → ${top}`);
for (const w of report.model?.warn ?? []) console.log(`warning: ${w}`);
for (const c of checks) console.log(`${c.pass ? 'ok  ' : 'FAIL'} ${c.check}: ${c.detail}`);
console.log(`to see it: open ${path.join(top, 'index.html')} in a browser (${(fs.statSync(path.join(top, 'index.html')).size / 1e6).toFixed(1)} MB, everything is inside it)`);
