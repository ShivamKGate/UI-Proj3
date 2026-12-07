# BubbleWatch Frontend

Svelte + Vite UI with WebGL based graphics. 

## Run locally

```bash
cd web
npm install
npm run dev
```

## Shivam's done so far

- App shell, header, synopsis panel, centered 4-bubble timeline
- CSS soap-bubble look (translucent + purple/green rim)
- Hover / select wiring from timeline → synopsis
- WebGL modules: `math`, `glutils`, `geometry`, `shaders`, `BubbleScene`
- Starfield + galaxy CSS backdrop
- Sphere draw / ray-pick code exists but is off (`showSpheres = false`) so the
  CSS bubbles stay the single aligned visual

## Nipun TODOs

Work left is mostly WebGL practice, data, motion, and polish:

1. **WebGL spheres on the rail** — set `BubbleScene.showSpheres = true`, then
   position/scale the four spheres so they sit on the same centers as the CSS
   bubbles (or replace the CSS fill and keep labels/ticks). Use the existing
   pick helpers in `math.js` / `BubbleScene.js`.
2. **Soap-film shader** — push purple / green iridescence on the WebGL
   spheres (course math only, no new libs). CSS already hints the look.
3. **Interaction polish** — hover scale, click, and synopsis sync through the
   WebGL pick path; section “popup” motion when a bubble activates.
4. **Research data** — replace `src/lib/bubbles.js` stubs with
   `../data/exports/{dotcom,housing,china_property,ai}/` per
   `docs/research/frontend_integration.md`.
5. **Responsive + a11y** — mobile timeline layout, keyboard focus, reduced
   motion.
