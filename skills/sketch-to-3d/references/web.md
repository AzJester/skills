# Web output

`node <skill>/scripts/web.mjs <model | --code module.js> --out <dir> [--play ...] [--end ...] [--base /path/] [--alt 'text'] [look options]`

Only `<dir>/sketch-to-3d/` goes on the site. `index.html`, `snippet.html` and `report.json` stay beside it.

## How it plays

| `--play` | Behavior |
|---|---|
| `view` (default) | Draws on once the element is 40% on screen |
| `load` | Draws on as soon as the page loads |
| `scroll` | Tied to scrolling: it starts as the element's top comes up from the bottom of the screen, and finishes when its middle reaches the middle of the screen. Scrolling back undraws it. Leave room to scroll below it |
| `pin` | Stays fixed in place while a tall track scrolls past, and the drawing follows how far through the track you are. The paste-in code includes the track |
| `hover` | Draws on while the pointer is over it, and rewinds when it leaves |
| `click` | A click draws it on; another click rewinds it |

| `--end` | Behavior |
|---|---|
| `hold` (default) | Stays on the render |
| `loop` | Pauses 1.5 s, then starts again |
| `spin` | Stays at the end; dragging turns the object |

`--drag` lets people turn it by dragging at any stage, sketch included (on by default with `--end spin`). `--stop sketch` or `--stop color` ends on the sketch or the color stage instead of the render, so people can turn the finished sketch in 3D.

`--size WxH` sets the element's shape (an aspect ratio, default `1080x1080`).

## Built-in care

- The render sits on the paper color, so the element blends into a page of that color instead of ending as a gray square. Change it with `--studio`.
- People who turn off motion in their system settings see the finished render straight away.
- Phones get fewer lines on very detailed objects, and at most 2x pixels.
- Plain paper shows while the 3D loads. `poster.jpg` shows only if the browser has no 3D. Give it a description with `--alt`.
- It only redraws when something changes, which saves battery.

## Putting it in a site

Put the `sketch-to-3d/` folder on the site at `/sketch-to-3d/` (or wherever `--base` says), then paste the first block of `snippet.html` where the object should appear. The code points at the site's root, so it works from any page.

- **Plain HTML, Webflow embed, Framer embed:** use the `<div>` and `<script type="module">` block. On Webflow or Framer, host the folder somewhere and pass that address with `--base https://.../sketch-to-3d/`.
- **React / Next.js:** put the folder in `public/sketch-to-3d/` and use the commented client component in `snippet.html`. It loads the player at runtime, and removes it when the component unmounts.
- **Several on one page:** give each `<div>` its own id (`--id`). Each needs its own folder, or share the player and point `model` at different files.

`mount(el, options)` returns a promise of `{seek(0..1), replay(), progress, destroy()}`, or `null` if the browser can't show 3D (the poster stays). A page can drive it itself, for example from a GSAP timeline. In `scroll` mode the scroll position takes over again on the next frame.

The model file is on the site for the player to load, so visitors can save it. For a design that has to stay private, use the video.

## Previewing

`index.html` has one tab per way of playing: Hero, Pinned scroll, Scroll into place, Sketch only and Hover. It opens on the version chosen with `--play`, and each tab shows its own code, so the user can try them all and pick one. `snippet.html` holds the version chosen with `--play`.

Everything is inside that one file, the model included, so it opens with a double-click, from a phone, or as a hosted page. Where the session can publish pages, publish it as it is (Claude's pages take up to 16 MB, and refuse 3D files kept beside the page). It's up to a third larger than the site folder, so a heavy model may need slimming first: `references/objects.md` shows how.

The site folder itself does need a web server, because there the player loads the model over the network.

## File size

The `report.json` check flags models over 8 MB. `references/objects.md` has a command that slims them. The player itself is about 1.2 MB (about 300 KB when the server compresses it).

## Inside an existing three.js app

To sketch an object that already lives in your own renderer and scene, import from `engine/stage.js` or `engine/sketch.js` and bundle them with your app.

- `createStage({canvas, object, width, height, opts})` brings its own renderer and studio, and gives `frame(t)`, `still(stage)` and `resize(w, h)`.
- `createSketchAny({root, scene, renderer, camera, pal, pro: true, multiply: true})` draws over your own scene: call `render({construct, major, ghost, lines, ink, colour})` with each stage from 0 to 1. A stage made by `createStage` also gives `stagesAt(t)`, the stage values at time `t`.

Inside the code the color stage keeps its original spelling, `colour`: `still('colour')`, and `colour: false` in the options of `mount` and `createStage`.
