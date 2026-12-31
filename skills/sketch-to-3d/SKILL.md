---
name: sketch-to-3d
description: Turns a 3D object into a hand-drawn marker sketch that draws itself on (circles, construction box, outlines, hatching, marker fill, color) and then wipes to the real 3D render. Makes a video at any size, with a see-through version and stage stills, and a live version for a web page with code to paste in. Opens GLB, GLTF, OBJ, FBX, STL, PLY, USDZ, 3MF and DAE files, three.js scenes, objects built in three.js code, and CAD parts (STEP) after a quick conversion. Use it whenever someone wants a 3D model, product or part shown as a sketch, a concept, marker, pencil or blueprint drawing of it, a drawn-on or sketch-to-render reveal, or a sketch effect in their brand colors for a video, a slide or a website, even if they don't name this skill. It needs a 3D object and can't trace a photo.
license: MIT
compatibility: Needs Node 18 or newer, ffmpeg for video, and Chrome, Edge or Chromium (setup downloads one if there is none). Runs in Claude's cloud workspace and in Claude Code.
metadata:
  version: "1.1.0"
  source: https://github.com/dannystuart/sketch-to-3d
---

# sketch-to-3d

Draws a 3D object as a designer's marker sketch, then wipes to the real render. Video and web use the same engine, so they match.

Order of the draw-on (6.9 s, or 5.8 s without color): circles on round parts, box guides, main outer lines, a faint pencil pass, darker tracing, marker fill with a hatched shadow, the color stage, the wipe to the render.

In the commands below, `<skill>` is the folder this file is in. Run them from the user's working folder with the full script path, so the results land there and not in the skill.

## Set up, once per computer or cloud workspace

`node <skill>/scripts/setup.mjs`

It installs the drawing tools in the user's cache folder, finds a browser to draw in (or downloads one), and draws a test picture. It must end with `Ready to draw.` If not, each `FAIL` line says what to do. A new cloud chat is a new workspace, so it's needed again there. The other scripts stop and say so if it hasn't run.

## Get a 3D object

- **A model file:** use it as it is. Keep the files that came with it (textures, an OBJ's `.mtl`) in the same folder.
- **A CAD file (STEP):** convert it first. `references/objects.md` has the three lines that do it.
- **three.js code:** use `--code <module.js>` instead of a model path. The module exports `default (THREE) => Object3D` (async is fine). For an existing three.js scene, write a small module like this that returns the object to sketch.
- **Only a photo, a drawing or an idea:** say that this needs a 3D object. Offer to build a simple one in code (`references/objects.md`). If the session has a tool that turns a picture into a 3D model, offer that too, and use the GLB it gives.

## Steps

1. **Check the object (seconds).**
   `node <skill>/scripts/render.mjs <model> --out <dir> --only stills --size <final size>`
   - Use the same `--size` and look options you'll use for the final output, so the stills are framed the same way. The web version defaults to `1080x1080`.
   - Read the warnings it prints, then look at `stages.png`, which has every stage on one sheet.
   - Fix problems with the options below, not by editing `engine/`.
2. **Show the user `stages.png`** before making the video or the web version. Then carry on without waiting, unless they asked to see it first or something is theirs to decide (which side is the front, whether a stand stays).
3. **Video:** `node <skill>/scripts/render.mjs <model> --out <dir> --size <same size> --fps 30 --hold 1`
   - 30 frames a second suits social posts and slides, and takes half as long as the default 60. Leave `--fps` out when smoothness matters more than time.
   - Without a graphics card (a cloud workspace) allow about 1 minute for 1080x1080 at 30 frames a second, 2 at 60, and 5 for 4K at 30. A see-through version doubles that. Give the command a 10-minute limit.
   - If a run is cut off, run the same command again. It keeps the frames it has and carries on.
4. **Web:** `node <skill>/scripts/web.mjs <model> --out <dir> --play scroll --end spin`. See `references/web.md`.
5. **Check before handing over.** Every check should print `ok`. Look at `moments.png` (ten frames of the video on one sheet), or open the web preview. `lines only build` runs only on a full video.

## Handing it over

- Send the files themselves and say what each one is for.
- The `.mp4` is small (about 4 MB for a square video). A see-through `.mov` made without a Mac is large: about 115 MB at 1920x1080 and 60 frames a second, half that at 30. If that's too big to send, cut it into parts with nothing lost: `ffmpeg -i <name>-seethrough.mov -c copy -f segment -segment_time 1.5 -reset_timestamps 1 part%d.mov`. They go back to back in the editor. For a web page, `--webm` is under a tenth of the size.
- The web preview, `index.html`, is one file with the model inside. It opens from a disk, a chat or a phone, and can be published as a private page where the session can host one.
- The web version carries the 3D model with it, and anyone who can open the page can save the model. If the design has to stay private, send the video.

## Options (render.mjs and web.mjs)

| Option | Use |
|---|---|
| `--size WxH` | Video frame, or the web element's shape. Any shape: `1080x1920` (vertical), `1080x1080` (square), `1080x1350` (portrait post), `1920x1080` (wide, slides), `3840x2160` (4K) |
| `--look marker\|classic` | `marker` (default) is the full look. `classic` is the earlier, plainer one |
| `--pal whitePaper\|redSheet\|pencil\|blueprint` | Paper and ink colors. Default `whitePaper`: red ink on white |
| `--ink '#hex'`, `--paper '#hex'` | The user's own colors. For a brand, take its main color as the ink and its page background as the paper, and set `--studio` to the same background. Light ink on dark paper works too, but there (and on `redSheet` and `blueprint`) the color stage moves to a white sheet: add `--no-color` to stay on the paper all the way |
| `--studio '#hex'` | The render's background. Video default: a light warm gray. When someone asks for red paper, keep it red with `--studio '#D9261C'`. The web version defaults to the paper color |
| `--az 38 --el 24` | Camera angle in degrees (around, and up). `--az 0` looks straight at the front, `90` at the right side |
| `--rot`, `--rotX` | Turn the object itself, in degrees (for models that face the wrong way or lie on their side: most STL and 3MF files need `--rotX -90`) |
| `--fit 1.35` | Framing. Smaller is closer. Thin parts like an antenna make objects sit small: try 1.0. The `inside the frame` check catches going too far |
| `--aim x,y,z` | Move the aim point, as a share of the object's size. A negative y moves the object up the frame: use it when a tall thin part leaves the body sitting low, e.g. `0,-0.12,0`. For a close-up on one part: `0.25,0,0` with `--fit 0.55` |
| `--turn 2.2` | Camera turn during the draw-on, in degrees per second (0 = still camera) |
| `--no-color` | Skip the color stage |
| `--stop sketch\|color` | End the draw-on on the finished sketch, or on the color stage, instead of the render |
| `--hold 1` | Extra seconds on the finished render at the end. Without it the render shows for about half a second |
| `--drop a,b` | Leave out meshes or materials by name (display stands, floors, backdrops). The names are in `report.json` |
| `--tone name=skip` | Per material: `skip` (hide in the sketch; use for clear glass over a dial), `dark`, `mid`, `light` |
| `--no-circles` | No circle guides (for organic shapes where they land on odd parts) |

For video only:

| Option | Use |
|---|---|
| `--only stills` | Just the stills and the report, in seconds |
| `--fps 60` | Frames a second |
| `--at 1,2.5` | Also save single frames at these seconds |
| `--alpha` | Also write a see-through `.mov`. On a Mac it's HEVC, which is small and opens in Final Cut, DaVinci, Keynote, and Premiere on a Mac. Elsewhere it's ProRes 4444 |
| `--prores` | The see-through `.mov` as ProRes 4444 on any computer. Large, and opens in any editor |
| `--webm` | A small see-through `.webm` for web pages |

`web.mjs` adds `--play`, `--end`, `--drag`, `--base`, `--alt` and `--id`: see `references/web.md`. Both scripts take `--help`. A misspelled option or a bad value stops at once with a plain message.

## Outputs

render.mjs writes into `--out`:

| File | What it is |
|---|---|
| `<name>.mp4` | The draw-on video |
| `<name>-seethrough.mov`, `.webm` | Only with `--alpha`, `--prores` or `--webm`. The paper is transparent; ink and the final render keep their color. For laying over other footage. If an editor shows black where it should be clear, use `--prores` |
| `stages.png` | Every stage on one sheet, for the check in step 1 |
| `stills/*.png` | One still per stage: `construct`, `lines`, `sketch`, `color`, `real` |
| `moments.png` | Ten frames on one sheet, for review |
| `report.json` | The model report, warnings and checks |

web.mjs writes:
- `sketch-to-3d/`, the only folder that goes on the site: `sketch-player.js` (three.js included), the model and the files it needs, `decoders/` for compressed models only, and `poster.jpg`
- `index.html`, a preview page with everything inside it
- `snippet.html`, the code to paste
- `report.json`

## What the warnings mean

- **One merged piece:** circles come only from round edges, and dark areas come from the model's colors. Usually fine.
- **Possible stand or floor:** leave it out with `--drop`, or it gets drawn as part of the object.
- **See-through glass:** add `--tone <material>=skip` so the dial or display under it shows in the sketch.
- **Mostly black:** the sketch is fine; the color stage will be dark.
- **No colors, or all nearly white:** the sketch is fine, but the final render is white on near-white. Give it a darker background with `--studio`.
- **Files that aren't beside it:** the model names textures that are missing, so parts come out white. Ask for the whole folder.
- **Very dense:** only the sharper folds get lines. Raw 3D scans come out as scribble; don't promise them.
- **Bending (skinned) parts, repeated (instanced) parts or point clouds:** these aren't drawn. Moving rigid parts are fine.

## Keep the look intact

`engine/sketch.js` holds the approved "marker v1" look. Tune one object with the options above.

If the engine itself must change, keep these rules:
- Lines only ever build. Nothing drawn early disappears until the marker fill covers it.
- Every stage is drawn on, not faded.
- Circles go only on real round parts.
- Hatching runs in one direction only.
- The shadow is hatch lines with no fill.

The `lines only build` check in `report.json` catches the first rule. It measures with the camera held still, so a failure means lines really disappear.
