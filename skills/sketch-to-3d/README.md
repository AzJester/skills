# sketch-to-3d

A skill for Claude that turns a 3D model into a marker sketch that draws itself on, then wipes to the real render. You get a video at any size, or a live version for a website.

The original is [dannystuart/sketch-to-3d](https://github.com/dannystuart/sketch-to-3d) (MIT), with a [live demo](https://dannystuart.github.io/sketch-to-3d/). This copy, version 1.1.0, keeps the author's look and drawing engine and adds what it needed to run in Claude's cloud workspace as well as on a computer. [What changed](#what-changed-from-the-original) is listed below.

The drawing goes in the order a designer would: circles on the round parts, a construction box, the outer lines, a faint pencil pass, darker tracing, marker fill with a hatched shadow, color, and then a wipe to the real thing. It takes about seven seconds.

It opens GLB, GLTF, OBJ, FBX, STL, PLY, USDZ, 3MF and DAE files, objects built in three.js code, and existing three.js scenes. STEP files from CAD work after a [three-line conversion](references/objects.md#cad-files).

## Install

**In the Claude app:** add this folder as a skill, zipped or as a packaged `sketch-to-3d.skill` file. There's nothing else to install by hand: Claude runs the setup in its own workspace the first time you ask for a sketch.

**In Claude Code:** copy this folder to `~/.claude/skills/sketch-to-3d`, then get the computer ready once:

```bash
node ~/.claude/skills/sketch-to-3d/scripts/setup.mjs
```

It needs [Node 18 or newer](https://nodejs.org) and [ffmpeg](https://ffmpeg.org/download.html). It installs the drawing tools (about 50 MB) in your cache folder, uses the Chrome or Edge you already have or downloads a small browser (about 110 MB), and draws a test picture. The last line should be `Ready to draw.`

## What to say to Claude

> Make a marker sketch video of chair.glb, square, for Instagram.

> I built a desk lamp in three.js code (lamp.js). Turn it into a sketch-to-render video, widescreen, and give me a see-through version I can drop over other footage in Premiere.

> Sketch this bracket (bracket.step) in our blue on white, for a slide.

> Make a red-paper sketch of boombox.glb. Skip the color, go straight from the sketch to the real thing. Frame it a bit tighter.

> I've got a kettle as an OBJ. Put it on my product page so it sketches itself in as people scroll, and they can drag to spin it at the end.

## Run it yourself

It works without Claude too:

```bash
node scripts/render.mjs chair.glb --out chair --size 1080x1080 --fps 30 --hold 1
```

```bash
node scripts/web.mjs chair.glb --out chair-web --play scroll --end spin
```

Open `chair-web/index.html` to see the web version. Add `--help` to either script for its options, or read them in [SKILL.md](SKILL.md). [references/web.md](references/web.md) covers putting it on a site, and [references/objects.md](references/objects.md) covers CAD files, building an object in code, and slimming a heavy model.

## Good to know

- **Made objects work best.** Raw 3D scans have no clean edges, so they come out as scribble.
- **Bending (rigged) parts, instanced copies and point clouds aren't drawn.** Moving rigid parts are fine.
- **Stands and floors** get drawn as part of the object unless you leave them out with `--drop`.
- **Without a graphics card** a 7-second square video takes about a minute at 30 frames a second. With one it's faster.
- **The web version carries the model with it.** Anyone who can open the page can save it.

## What changed from the original

The picture is the same. Five looks and a see-through run were drawn with both versions in the same browser, and all 381 frames matched to the pixel.

**Runs in more places**
- One setup script replaces the separate install steps. It keeps the tools in the cache folder, because Claude's cloud can keep saved skills read-only.
- It draws in whichever Chrome, Edge or Chromium is there. The original stops if one exact build of Playwright's browser is missing.
- A cut-off run carries on from the frames it already drew. A browser that loses its 3D is restarted, where the original could save blank pictures and report success.
- Without a graphics card it's nearly twice as fast: a square test video took 60 seconds instead of 109 on two cores. Each light's shadow is worked out once, and the frames are shared between browsers.

**Better results**
- Colors in the video match the stills. The original's file didn't say which color rules it used, so players shifted them.
- `--ink` and `--paper` draw in your own colors. Light ink on dark paper now shows, which also fixes the `blueprint` palette in the default look.
- OBJ files keep their colors, late textures are waited for, painted PLY files show their paint, and round parts in STL and 3MF files are smooth instead of faceted.
- The see-through version stays see-through on any paper. On colored paper the original's turned solid white during the color stage.
- `--webm` adds a small see-through version, and the see-through `.mov` made without a Mac is less than half its former size.
- The web preview is one self-contained file. The original's needed a local web server, and Claude's hosted pages refused its model file.

**Clearer when something's wrong**
- Misspelled options, bad values, damaged files and CAD formats stop at once with a plain message. A model with no colors gets a warning, because it would end as white on white.
- The self-checks give fewer false alarms. "Lines only build" measures the whole picture, and a chair is no longer called too small for having thin legs.

The author's demo site and its build files aren't included.

## What was tested

Tested on Linux: Node 18, 20, 22 and 24, two Chromium versions, 19 test files across the formats above, and the web version in a desktop window, at phone size, with motion turned off and with no 3D. **The Windows and Mac paths are written but haven't been run.** `setup.mjs` ends with a test drawing, so it shows straight away whether a computer is fine.

## What's in this folder

| Path | What it is |
|---|---|
| `SKILL.md` | The instructions Claude reads |
| `engine/` | The drawing itself (three.js) and the web player |
| `scripts/` | `setup.mjs`, `render.mjs` (video) and `web.mjs` (web) |
| `references/` | More on the web version, and on getting a 3D object |
| `assets/lamp.js` | A sample object in code, also used by setup's test drawing |
| `evals/` | The author's three test cases: a lamp in code, a boombox GLB and a kettle OBJ |

## Credits

- Skill, look and engine by [dannystuart](https://github.com/dannystuart) and contributors.
- The boombox model is from [Poly Haven](https://polyhaven.com), released as CC0. The lamp and kettle were made for the original project.
- Built on [three.js](https://threejs.org) (MIT), with [Playwright](https://playwright.dev) and [esbuild](https://esbuild.github.io) for recording and packing.

## License

[MIT](LICENSE).
