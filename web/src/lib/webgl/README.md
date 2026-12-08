# WebGL (pure math, no libraries)

Pure math helpers (matrices, Blinn-Phong, ray–sphere pick, cubic Bézier). No Three.js / gl-matrix.

| File | Purpose |
|------|---------|
| `math.js` | matrices, lookAt, screen ray, ray–sphere, cubic Bézier |
| `glutils.js` | createProgram, uniforms, canvas resize |
| `geometry.js` | UV sphere mesh, star points |
| `shaders.js` | bubble (Blinn-Phong, fresnel, thin-film, sine jiggle) + stars (twinkle + cubic Bézier drift) |
| `BubbleScene.js` | starfield, spheres synced to the timeline buttons, hover springs |

The WebGL spheres are the visible bubbles. The timeline buttons are transparent hit areas that `syncFromDom` measures; the CSS soap look only applies under `body.no-webgl`.

Rendering uses a premultiplied-alpha canvas with `blendFunc(ONE, ONE_MINUS_SRC_ALPHA)`, so shaders must output `vec4(color * a, a)`.
