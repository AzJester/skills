# Getting a 3D object to draw

Read this for a CAD file, a model that opens badly or is too heavy, or when there's no model yet.

## Which file to ask for

GLB is the best choice: one file, with colors, that stands the right way up.

| File | What to know |
|---|---|
| GLB, FBX, USDZ, DAE | Fine as they are |
| GLTF | Keep its `.bin` and picture files in the same folder |
| OBJ | Keep its `.mtl` and pictures in the same folder, or it comes out white |
| 3MF | Colors come through if the file has them. Usually lies on its side: add `--rotX -90` |
| STL | Shape only, no colors. Usually lies on its side: add `--rotX -90` |
| PLY | Only if it has surfaces. A cloud of points can't be drawn |

After `--rotX`, look at the stills again and use `--az` or `--rot` to pick the side that faces the camera.

A model draws best when each real part is its own mesh, round parts are properly round, and the colors are on the materials. Raw 3D scans have no clean edges and come out as scribble.

## CAD files

STEP converts with build123d, a free Python library (about 600 MB on disk with everything it needs):

```bash
pip install build123d        # add --break-system-packages in Claude's cloud workspace
```

```python
from build123d import import_step, export_gltf
export_gltf(import_step('part.step'), 'part.glb', binary=True, linear_deflection=0.05, angular_deflection=0.15)
```

Colors from the STEP file come through, and the part stands upright. `linear_deflection` is how far, in millimeters, the flat faces may sit from the true curve. A thousandth of the part's longest side is a good value; smaller is smoother and heavier.

For a program's own format (SLDPRT, IPT, F3D and the like), ask for a GLB or STEP export. Blender exports GLB from File > Export > glTF 2.0.

Convert here or on the user's computer. A free online converter means uploading their design to a stranger.

## Building one in code

This suits simple made things: furniture, lamps, mugs, bottles, tools, brackets, gadgets. It doesn't suit people, animals, plants or cloth.

`assets/lamp.js` shows the form: a module that exports `default (THREE) => Object3D`. It can also `import` from `three` and `three/addons/...`. What makes it draw well:

- **One mesh per real part, each with a `name`**, so `--drop` and `--tone` can reach it. Don't merge parts, and don't use `InstancedMesh`.
- **Real proportions**, standing on y = 0 with the front facing +Z. The default camera sees the front and the right side (+X) from a little above.
- **Round parts** from `CylinderGeometry`, `TorusGeometry` or `LatheGeometry` with 64 segments or more. The circle guides come from them.
- **Colors on the materials** (`MeshStandardMaterial`). Darker materials get darker marker.
- **`side: THREE.DoubleSide`** on anything open, like a cup.

Look at `stages.png`, fix the proportions, and only then make the video. An object built this way is a stand-in for the real thing, so tell the user that.

## A model that's too heavy

Dense models draw slowly, and a web page should stay under 8 MB. This slims a GLB (a 28 MB test model came out at 0.6 MB):

```bash
npx --yes @gltf-transform/cli optimize heavy.glb light.glb --compress draco --texture-compress webp --instance false --join false --flatten false --palette false
```

Keep the four `false` switches. Without them it merges parts and colors, and the sketch loses the lines and tones between them.
