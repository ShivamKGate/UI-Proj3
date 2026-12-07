# WebGL (pure math, no libraries)

Course-only helpers (`exam2` cubes math, Blinn-Phong, ray–sphere pick). No Three.js / gl-matrix.

| File | Purpose |
|------|---------|
| `math.js` | matrices, lookAt, screen ray, ray–sphere |
| `glutils.js` | createProgram, uniforms, canvas resize |
| `geometry.js` | UV sphere mesh, star points |
| `shaders.js` | bubble + star GLSL |
| `BubbleScene.js` | stars (+ optional spheres via `showSpheres`) |

Timeline CSS owns the visible soap bubbles. Set `showSpheres = true` and align to the rail when wiring WebGL spheres back in.
