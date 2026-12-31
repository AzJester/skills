#!/usr/bin/env node
// Render the marker-sketch draw-on of one object to video, stills and a moments strip, plus a self-check report.
//   node render.mjs <model file | --code module.js> --out <dir> [options]        (--help lists the options)
// Frames are saved as they're drawn: if a run is cut off, the same command picks up where it stopped.
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {bundle, canEncode, fail, ffmpeg, FFMPEG_HELP, hasFfmpeg, launchBrowser, lookFrom, oneOf, readOptions, serve, SKILL} from './lib.mjs';

const USAGE = `usage: render.mjs <model file | --code module.js> --out <dir> [options]
  --only stills            stills and report only (seconds; do this before a video)
  --size 1080x1920         any frame size            --fps 60
  --look marker|classic    --pal whitePaper|redSheet|pencil|blueprint
  --ink '#hex'             draw in your own ink      --paper '#hex'   on your own paper
  --az 38 --el 24          camera, in degrees        --turn 2.2       camera turn, degrees a second
  --rot 0 --rotX 0         turn the object itself    --fit 1.35       framing (smaller is closer)
  --aim x,y,z              move the aim point, as a share of the object's size
  --no-color               skip the color stage      --no-circles     no circle guides
  --drop name,name         leave out meshes or materials (stands, floors)
  --tone name=skip         a material's tone: skip, dark, mid or light
  --stop sketch|color      end there instead of on the render
  --studio '#hex'          the render's background   --hold 1         extra seconds at the end
  --at 1,2.5               also save single frames at these seconds
  --alpha                  also a see-through .mov for editors (small HEVC on a Mac, large ProRes 4444 elsewhere)
  --prores                 the same, always as ProRes 4444
  --webm                   also a small see-through .webm for web pages
  --browsers 2             how many browsers draw at once (default: chosen for this computer)`;
const {o, file, name} = readOptions({fps: 'number', only: oneOf('stills'), at: 'numbers', alpha: 'flag', prores: 'flag', webm: 'flag', browsers: 'number'}, USAGE);

const fps = o.fps ?? 60;
if (!Number.isInteger(fps) || fps < 1 || fps > 120) fail('--fps needs a whole number from 1 to 120');
if (o.browsers !== undefined && (!Number.isInteger(o.browsers) || o.browsers < 1 || o.browsers > 16)) fail('--browsers needs a whole number from 1 to 16');
const [W, H] = (o.size ?? [1080, 1920]).map((n) => n + (n % 2)); // video files need even sides
const look = lookFrom(o);
const video = o.only !== 'stills';
const seeThrough = video && (o.alpha || o.prores || o.webm);
if (video && !hasFfmpeg()) fail(`making a video needs ffmpeg, which isn't installed. ${FFMPEG_HELP}`);
const out = path.resolve(o.out ?? 'sketch-out');
try {
  fs.mkdirSync(path.join(out, 'stills'), {recursive: true});
  fs.accessSync(out, fs.constants.W_OK);
} catch (e) {
  fail(`can't write in ${out} (${e.code}). Choose another folder with --out`);
}
const started = Date.now();
const time = (s) => (s < 90 ? `${Math.max(1, Math.round(s))} s` : `${(s / 60).toFixed(1)} min`);

// ------------------------------------------------------------ the page: the stage, the object, and hooks for the recorder

const js = await bundle(`import {createStage, loadModel, inspect} from ${JSON.stringify(path.join(SKILL, 'engine', 'stage.js'))};
${o.code ? `import * as own from ${JSON.stringify(file)};` : ''}
const cfg = window.__CFG;
document.body.style.margin = '0';
const canvas = document.createElement('canvas');
document.body.appendChild(canvas);
// a browser can drop its 3D (on a cold start, or when memory runs short) and then hands back blank pictures without a
// word. Remember it, and refuse to draw: the recorder then starts a fresh browser
let dropped = false;
canvas.addEventListener('webglcontextlost', () => (dropped = true));
let report;
const object = async (THREE, renderer) => {
  ${o.code ? `const made = typeof own.default === 'function' ? await own.default(THREE) : own.default;
  if (!made?.isObject3D) throw new Error('the module needs "export default (THREE) => ..." that returns a three.js object');` : `const made = await loadModel(${JSON.stringify(`/model/${encodeURIComponent(path.basename(file))}`)}, renderer, '/decoders/').catch((e) => {
    throw new Error('the file would not open (' + (e?.message ?? e) + '). It may be damaged, or not what its name says');
  });`}
  report = inspect(made, cfg.opts);
  let solid = 0;
  made.traverse((m) => (solid += m.isMesh && !m.isSkinnedMesh && !m.isInstancedMesh ? 1 : 0));
  if (!solid) throw new Error('there is nothing in it the sketch can draw' + (report.warn.length ? ' (' + report.warn.join('; ') + ')' : ''));
  return made;
};
try {
  const st = await createStage({canvas, object, width: cfg.width, height: cfg.height, opts: cfg.opts});
  const gl = st.renderer.getContext();
  const one = new Uint8Array(4);
  const alive = () => {
    if (!cfg.opts.alpha) one[3] = 0, gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one);
    if (dropped || gl.isContextLost() || (!cfg.opts.alpha && one[3] === 0)) throw new Error('LOST_3D');
  };
  const grab = () => (alive(), canvas.toDataURL('image/png'));
  // ink on the page: how far each pixel is from the paper, summed (for the "lines only build" check). Summed on the
  // whole picture: on a small, blurred copy the paper's own grain drowned out the first faint lines
  const g = st.ground.replace('#', '');
  const P = [0, 2, 4].map((i) => parseInt(g.slice(i, i + 2), 16));
  const px = new Uint8Array(cfg.width * cfg.height * 4);
  const ink = () => {
    alive();
    gl.readPixels(0, 0, cfg.width, cfg.height, gl.RGBA, gl.UNSIGNED_BYTE, px);
    let s = 0;
    for (let i = 0; i < px.length; i += 4) s += Math.abs(P[0] - px[i]) + Math.abs(P[1] - px[i + 1]) + Math.abs(P[2] - px[i + 2]);
    return s / 765 / (px.length / 4);
  };
  window.FRAME = (t) => (st.frame(t), grab());
  // the same moment with the camera held still: what the lines-only-build check measures
  window.INK_AT = (t) => (st.frame(t, {turn: false}), ink());
  window.STILL = (s) => (st.still(s) === false ? null : grab());
  window.INFO = () => {
    st.still('real');
    alive();
    const e = gl.getExtension('WEBGL_debug_renderer_info');
    return {report, sketch: st.info, bounds: st.bounds(), duration: st.duration, graphics: String(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER))};
  };
  window.READY = true;
} catch (e) {
  window.FAILED = dropped ? 'LOST_3D' : String(e?.message ?? e);
}
`);
const site = await serve({js, modelDir: o.code ? null : path.dirname(file)});

// ------------------------------------------------------------ browsers that draw

const missing = new Set(); // files the model asks for that aren't there
const complaints = new Set();
async function openPage(opts) {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage({viewport: {width: W, height: H}, deviceScaleFactor: 1});
    const broke = new Promise((_, no) => page.on('pageerror', (e) => no(new Error(e.message))));
    broke.catch(() => {});
    page.on('response', (r) => r.status() === 404 && missing.add(decodeURIComponent(new URL(r.url()).pathname.replace('/model/', ''))));
    page.on('console', (m) => m.type() === 'error' && !/^Failed to load resource|Couldn't load texture/.test(m.text()) && complaints.add(m.text().split('\n')[0].slice(0, 300)));
    await page.addInitScript((c) => (window.__CFG = c), {width: W, height: H, opts});
    await page.goto(site.url);
    await Promise.race([page.waitForFunction(() => window.READY || window.FAILED, null, {timeout: 300000}), broke]);
    const failed = await page.evaluate(() => window.FAILED);
    if (failed) throw new Error(failed);
    return {browser, page};
  } catch (e) {
    await browser.close().catch(() => {});
    throw e;
  }
}
const restarts = {count: 0};
/** a page that draws, and starts over in a fresh browser if the one it's in loses its 3D or crashes */
function painter(opts) {
  let at = null;
  return {
    async ask(what, arg) {
      for (let go = 1; ; go++) {
        try {
          at ??= await openPage(opts);
          return await at.page.evaluate(([f, a]) => window[f](a), [what, arg]);
        } catch (e) {
          await at?.browser.close().catch(() => {});
          at = null;
          if (go === 4 || !/LOST_3D|has been closed|crashed|disconnected|Target closed/i.test(e.message)) throw e;
          restarts.count++;
        }
      }
    },
    close: async () => (await at?.browser.close().catch(() => {}), (at = null)),
  };
}
const png = (d) => Buffer.from(d.slice(d.indexOf(',') + 1), 'base64');
const save = (to, data) => (fs.writeFileSync(`${to}.part`, data), fs.renameSync(`${to}.part`, to)); // never leaves half a file

/** draw a list of {file, what, arg}, shared out between browsers. What an earlier run already drew is kept */
async function drawAll(jobs, opts, count, first) {
  const todo = jobs.filter((j) => !fs.existsSync(j.file));
  const had = jobs.length - todo.length;
  if (had) console.log(`picking up where the last run stopped: ${had} of ${jobs.length} pictures already drawn`);
  const from = Date.now();
  let next = 0;
  let drawn = 0;
  let said = from;
  const crew = [first, ...Array.from({length: Math.max(0, Math.min(count, todo.length) - (first ? 1 : 0))}, () => painter(opts))].filter(Boolean);
  try {
    await Promise.all(crew.map(async (p) => {
      while (next < todo.length) {
        const j = todo[next++];
        const got = await p.ask(j.what, j.arg);
        save(j.file, typeof got === 'string' ? png(got) : String(got));
        drawn++;
        const now = Date.now();
        if (now - said > 15000 && drawn < todo.length) {
          said = now;
          console.log(`drawing: ${had + drawn} of ${jobs.length}, about ${time(((now - from) / drawn) * (todo.length - drawn) / 1000)} to go`);
        }
      }
    }));
  } finally {
    await Promise.all(crew.map((p) => p.close()));
  }
}

/** the folder for one job's frames: the same command finds it again; a changed object or option gets a new one */
function workFolder(opts) {
  const used = [...site.served].sort().map((f) => [f, fs.statSync(f).size, fs.statSync(f).mtimeMs]);
  const key = crypto.createHash('sha256').update(JSON.stringify([js, W, H, fps, opts, used])).digest('hex').slice(0, 12);
  const dir = path.join(out, '.frames', key);
  fs.mkdirSync(dir, {recursive: true});
  // a run that was cut off in the background may still be drawing here: two at once would trip over each other
  const claim = path.join(dir, 'in-use');
  try {
    const pid = Number(fs.readFileSync(claim, 'utf8'));
    if (pid !== process.pid && Date.now() - fs.statSync(claim).mtimeMs < 20000 && process.kill(pid, 0)) fail(`an earlier run of this same command is still drawing (process ${pid}). Wait for it to finish; the result will be in ${out}`);
  } catch {
    // no claim, or its run is gone
  }
  const beat = () => {
    try {
      fs.writeFileSync(claim, String(process.pid));
    } catch {
      // the folder was cleared: nothing to hold
    }
  };
  beat();
  setInterval(beat, 5000).unref();
  return dir;
}

/** several pictures on one sheet, for a quick look */
async function sheet(files, to, columns) {
  if (!hasFfmpeg()) return;
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sketch-to-3d-'));
  files.forEach((f, i) => fs.copyFileSync(f, path.join(dir, `s_${String(i).padStart(2, '0')}.png`)));
  const rows = Math.ceil(files.length / columns);
  await ffmpeg(['-framerate', '1', '-i', 's_%02d.png', '-vf', `scale=${Math.round((360 * W) / H)}:360,tile=${columns}x${rows}:color=0xE9E7E2`, '-frames:v', '1', 'sheet.png'], dir);
  fs.copyFileSync(path.join(dir, 'sheet.png'), to);
  fs.rmSync(dir, {recursive: true, force: true});
}

// ------------------------------------------------------------ the run

async function main() {
  const lead = painter(look);
  const info = await lead.ask('INFO');

  // stills of each stage, and all of them on one sheet
  const stages = [];
  for (const [stage, as] of [['construct', 'construct'], ['lines', 'lines'], ['sketch', 'sketch'], ['colour', 'color'], ['real', 'real']]) {
    const to = path.join(out, 'stills', `${as}.png`);
    const d = await lead.ask('STILL', stage);
    if (!d) fs.rmSync(to, {force: true});
    else save(to, png(d)), stages.push(to);
  }
  await sheet(stages, path.join(out, 'stages.png'), W > 1.3 * H || (stages.length === 4 && W > 0.8 * H) ? 2 : W > 0.8 * H ? 3 : stages.length);
  // single frames at chosen times (seconds): --at 1,2.5
  for (const t of o.at ?? []) save(path.join(out, 'stills', `at-${t}.png`), png(await lead.ask('FRAME', t)));

  const checks = [];
  const b = info.bounds;
  // the object's longest side (without stray thin parts, like an antenna) against the frame's short side
  const share = Math.max(...[b.core, b.bulk].flatMap((s) => [s[2] - s[0], s[3] - s[1]])) / Math.min(b.W, b.H);
  checks.push({check: 'object fills the frame', pass: share >= 0.495, detail: `its longest side is ${Math.round(share * 100)}% of the frame's short side (needs 50% or more; closer with a lower --fit)`});
  checks.push({check: 'object inside the frame', pass: b.x0 > -0.02 * b.W && b.x1 < 1.02 * b.W && b.y0 > -0.02 * b.H && b.y1 < 1.02 * b.H, detail: `box ${[b.x0, b.y0, b.x1, b.y1].map(Math.round).join(',')} in ${b.W}x${b.H}`});
  checks.push({check: 'circle guides found', pass: (info.sketch.circles ?? 0) > 0 || look.circles === false, detail: `${info.sketch.circles} circles`});

  // without a graphics card, drawing is processor work: one browser per core shares it out. With one, a single browser
  // keeps it busy
  const software = /swiftshader|llvmpipe|softpipe|software|basic render/i.test(info.graphics);
  const cores = os.availableParallelism?.() ?? os.cpus().length;
  const count = o.browsers ?? (software ? Math.max(1, Math.min(4, cores, Math.floor(os.totalmem() / 2e9))) : 1);
  const n = Math.round(info.duration * fps);
  const made = [];
  const frame = (dir, i) => path.join(dir, `f_${String(i).padStart(5, '0')}.png`);
  const HD = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']; // says which color rules the file uses, so players show the stills' colors
  const toHD = (format) => ['-vf', `scale=out_color_matrix=bt709:out_range=tv,format=${format}`];

  if (video) {
    const dir = workFolder(look);
    const fillStart = look.look === 'classic' ? 2.2 : 3.3; // the marker fill starts here
    const every = Math.max(1, Math.round(fps / 10));
    const frames = Array.from({length: n}, (_, i) => ({file: frame(dir, i), what: 'FRAME', arg: i / fps}));
    const inks = Array.from({length: Math.ceil(n / every)}, (_, k) => k * every).filter((i) => i / fps < fillStart).map((i) => ({file: path.join(dir, `ink_${String(i).padStart(5, '0')}.txt`), what: 'INK_AT', arg: i / fps}));
    console.log(`drawing ${n} frames (${info.duration.toFixed(1)} s at ${fps} a second)${software ? ` without a graphics card, on ${count} ${count === 1 ? 'browser' : 'browsers'}` : ''}. If this is cut off, run the same command again to carry on`);
    await drawAll([...frames, ...inks], look, count, lead);

    const mp4 = path.join(out, `${name}.mp4`);
    await ffmpeg(['-framerate', String(fps), '-i', 'f_%05d.png', ...toHD('yuv420p'), '-c:v', 'libx264', '-crf', '16', ...HD, '-movflags', '+faststart', mp4], dir);
    made.push(`video → ${mp4} (${n} frames, ${info.duration.toFixed(1)} s)`);
    // moments: ten frames on one sheet
    await sheet(Array.from({length: 10}, (_, k) => frame(dir, Math.round(((k + 0.5) / 10) * (n - 1)))), path.join(out, 'moments.png'), W > 1.3 * H ? 2 : 5);
    const ink = inks.map((j) => [j.arg, Number(fs.readFileSync(j.file, 'utf8'))]);
    let worst = 0;
    let when = 0;
    for (let i = 1; i < ink.length; i++) {
      const d = (ink[i][1] - ink[i - 1][1]) / Math.max(ink[i - 1][1], 1e-6);
      if (d < worst) (worst = d), (when = ink[i][0]);
    }
    checks.push({check: 'lines only build (no ink drops before the fill)', pass: worst > -0.03, detail: `largest drop ${Math.round(-worst * 100)}%${worst < 0 ? ` at ${when.toFixed(1)} s` : ''} (measured with the camera held still)`});
    if (!seeThrough) fs.rmSync(path.join(out, '.frames'), {recursive: true, force: true});
  } else await lead.close();

  if (seeThrough) {
    // the see-through version: same draw-on, paper transparent
    const opts = {...look, alpha: true};
    const dir = workFolder(opts);
    console.log(`drawing the see-through version: ${n} more frames`);
    await drawAll(Array.from({length: n}, (_, i) => ({file: frame(dir, i), what: 'FRAME', arg: i / fps})), opts, count);
    const write = async (to, codec) => {
      await ffmpeg(['-framerate', String(fps), '-i', 'f_%05d.png', ...codec, to], dir);
      made.push(`see-through → ${to} (${Math.max(1, Math.round(fs.statSync(to).size / 1e6))} MB)`);
    };
    if (o.alpha || o.prores) {
      // HEVC with transparency is small, but only a Mac can write it. ProRes 4444 is large and opens in any editor
      const hevc = !o.prores && process.platform === 'darwin' && canEncode('hevc_videotoolbox');
      if (!o.prores && !hevc) console.log('only a Mac can write the small HEVC kind, so the .mov is ProRes 4444: larger, and it opens in any editor');
      await write(path.join(out, `${name}-seethrough.mov`), hevc ? ['-c:v', 'hevc_videotoolbox', '-alpha_quality', '0.9', '-q:v', '65', '-tag:v', 'hvc1', '-pix_fmt', 'bgra'] : [...toHD('yuva444p10le'), '-c:v', 'prores_ks', '-profile:v', '4444', '-alpha_bits', '8', '-qscale:v', '12', ...HD]);
    }
    if (o.webm) await write(path.join(out, `${name}-seethrough.webm`), [...toHD('yuva420p'), '-c:v', 'libvpx-vp9', '-crf', '18', '-b:v', '0', '-row-mt', '1', '-cpu-used', '3', '-auto-alt-ref', '0', ...HD]);
    fs.copyFileSync(frame(dir, Math.round(n * 0.55)), path.join(out, 'stills', 'seethrough-check.png'));
    fs.rmSync(path.join(out, '.frames'), {recursive: true, force: true});
  }

  const warn = [...(info.report?.warn ?? [])];
  if (missing.size) warn.push(`the model asks for files that aren't beside it, so their colors are missing: ${[...missing].slice(0, 8).join(', ')}`);
  for (const c of complaints) warn.push(`the drawing engine said: ${c}`);
  const {cal, ...sketch} = info.sketch ?? {}; // cal is internal (color calibration), not a check
  // the files the model turned out to use: what has to travel with it onto a website
  const files = [...site.served].map((f) => path.relative(path.dirname(file), f).split(path.sep).join('/')).sort();
  const decoders = [...site.decoded].sort();
  const drawnBy = {graphics: info.graphics, browsers: video ? count : 1, restarts: restarts.count, seconds: Math.round((Date.now() - started) / 1000)};
  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify({object: path.basename(file), size: `${W}x${H}`, ...(video ? {fps, seconds: +info.duration.toFixed(2)} : {}), settings: look, model: {...info.report, warn, ...(files.length ? {files} : {}), ...(decoders.length ? {decoders} : {})}, sketch, checks, drawnBy}, null, 2));
  for (const m of made) console.log(m);
  console.log(`${video ? 'stills, moments' : 'stills'} and report → ${out} (${time((Date.now() - started) / 1000)})`);
  for (const w of warn) console.log(`warning: ${w}`);
  for (const c of checks) console.log(`${c.pass ? 'ok  ' : 'FAIL'} ${c.check}: ${c.detail}`);
}

try {
  await main();
  site.close();
} catch (e) {
  site.close();
  const m = e.message.replace(/^page\.\w+: (Error: )?/, '').split('\n    at ')[0];
  fail(m.includes('LOST_3D') ? 'the browser keeps losing its 3D. Close other programs that use a lot of memory, or try a smaller --size' : e.noBrowser ? m : `couldn't draw ${path.basename(file)}: ${m}`);
}
