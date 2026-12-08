# BubbleWatch — Project Documentation

**Team:** Shivam Kharangate, Nipun Chandra  
**Live app:** [https://shivamkgate.github.io/UI-Proj3/](https://shivamkgate.github.io/UI-Proj3/)  
**Source:** [github.com/shivamkgate/UI-Proj3](https://github.com/shivamkgate/UI-Proj3)  
**Demo video:** [YouTube — BubbleWatch demo](https://www.youtube.com/watch?v=hFTIsvyepHM)

---

## 1. The problem

Economic bubbles are usually taught as dense charts, long articles, or hindsight narratives. That format makes it hard to:

- see **four major boom–bust cycles side by side** (dot-com, housing, China property, AI boom),
- connect **primary data** (Fed series, SEC filings, BIS prices, Epoch AI compute) to a story people can follow,
- notice **repeating patterns** (cheap money, leverage, narrative outrunning cash flow) without drowning in spreadsheets.

The cost of misunderstanding is real: the NASDAQ drawdown of 2000–2002 erased roughly **$5 trillion** of market value; the housing crisis pushed US unemployment from **4.6% to 9.6%**. AI capex today is running far ahead of free cash flow for several hyperscalers. People need a way to **read the arithmetic**, not just the headlines.

We specifically wanted a **minimalistic, simple home experience** so a newcomer — someone without a finance background — could open the page and immediately understand *what to do* and *what they are learning*, without a wall of charts or jargon first.

## 2. How the UI addresses it

BubbleWatch is an **interactive documentary**: a space-themed timeline of four “soap bubbles,” each opening into a scroll story with charts drawn from a reproducible research pipeline.

| Need | UI response |
|------|-------------|
| Educate newcomers | One clear timeline; no dashboard clutter on first paint |
| Compare cycles | Four bubbles on one rail, alternating above/below for clear scanning |
| Orient quickly | Hover synopsis card opposite the bubble (never covering neighbors) |
| Go deep without losing context | Click → chapter hero + sticky scroll sections with live charts |
| Trust the numbers | JSON exports from FRED, SEC, BIS, World Bank, Epoch AI — no invented series |
| Feel the metaphor | Pure WebGL soap spheres (fresnel, thin-film color, hover jiggle) over a drifting starfield |

---

## 3. Design decisions

### First home-page sketch

The starting sketch locked the interaction model before visuals: a single horizontal rail, four numbered stops, alternating popups for synopsis text.

![Early home wireframe — timeline of 4 bubbles with synopsis popups](docs/screenshots/00-design-home-wireframe.jpg)

**Intent from the sketch:** “a timeline of 4 bubbles; each section pops up a bubble & synopsis.” Keep the first viewport educational and scannable — not a data dump.

**Minimal for newcomers.** We kept the landing screen sparse on purpose: brand + short instruction + four bubbles. A visitor should learn the *shape* of four crises before choosing one to study. Detail (charts, tooltips, caveats) only appears after a deliberate hover or click.

**One composition, not a dashboard.** The first screen is a single scene: brand box, rail, four bubbles. Stats and charts appear only after a deliberate click.

**Metaphor as navigation.** Bubbles are both visual and interaction targets. Alternating placement (below / above / below / above) mirrors a timeline without crowding labels — the same rhythm as the wireframe.

**Progressive disclosure.** Hover = short synopsis. Click = full chapter. Charts appear as you scroll, so narrative and data stay paired.

**Atmosphere without noise.** Nebula CSS + WebGL stars establish mood; body text stays high-contrast and short. Reduced-motion users get a quieter path (no star drift / bubble springs).

**Data–UI split.** Research lives under `research/` and `data/exports/`. The frontend never scrapes filings; it only fetches chapter/chart JSON.

---

## 4. Interface walkthrough

### Home timeline

![Home timeline with four WebGL bubbles](docs/screenshots/01-home-timeline.png)

- **Header** (top-left): project name, one-line instruction, team names.
- **Rail:** chronological axis across the viewport.
- **Bubbles 1–4:** Dot-com, Housing, China property, AI boom — translucent WebGL spheres with iridescent rims.
- **Labels / years** sit outside each bubble so the sphere stays clean.

### Hover synopsis

![Housing bubble hover card below the rail](docs/screenshots/02-hover-synopsis.png)

- Hover (or keyboard focus) opens a frosted card in the **empty half** of that column (opposite the bubble).
- Card shows bubble index, period, title, short synopsis, and “Click to open the story.”
- The hovered sphere gently scales and jiggles; cursor motion near the surface adds a soft dent.

### Chapter hero

![Dot-com presentation hero](docs/screenshots/03-presentation-hero.png)

- Click a bubble → fullscreen story mode.
- Hero states the chapter title, period, and opening thesis.
- **Back** returns to the timeline; Escape also exits.
- Prompt to scroll into chart chapters.

### Scroll story + charts

![Chapter section with bubble hero and NASDAQ vs Fed Funds chart](docs/screenshots/04-scroll-chart.png)

Each chapter pairs narrative copy with a chart from `data/exports/`. Charts animate with scroll progress; hover tooltips show date, series value, organization, and units. Below are the strongest views across all four bubbles.

#### Dot-com

![NASDAQ price and drawdown with tooltip](docs/screenshots/05-dotcom-nasdaq-drawdown.png)

![NASDAQ 60-day volatility with tooltip](docs/screenshots/06-dotcom-volatility.png)

- Drawdown chart makes the **−77.9%** retrace readable as both price and fraction-from-peak.
- Realised-vol chart shows stress rising before the popular “top” narrative.

#### Housing

![Fed funds vs mortgage rates](docs/screenshots/16-housing-fed-mortgage.png)

![Case-Shiller home price index with tooltip](docs/screenshots/07-housing-case-shiller.png)

![Crisis-era bank leverage with multi-series tooltip](docs/screenshots/08-housing-bank-leverage.png)

![Cross-country GDP and unemployment bar chart with tooltip](docs/screenshots/09-housing-gdp-unemployment.png)

- Cheap-money setup → Case-Shiller boom → leverage at financials → **percentage-point** scars by country (bar chart with country-level tooltip).

#### China property

![China credit-to-GDP gap](docs/screenshots/11-china-credit-gap.png)

![China residential property prices with tooltip](docs/screenshots/10-china-property-prices.png)

- BIS credit gap and residential price index carry the post-2008 leverage story without needing redistributed HKEXnews PDFs.

#### AI boom

![Epoch AI training-compute scatter with model tooltip](docs/screenshots/12-ai-compute-scatter.png)

![NVIDIA revenue with tooltip](docs/screenshots/13-ai-nvda-revenue.png)

![Hyperscaler capex multi-series with tooltip](docs/screenshots/14-ai-hyperscaler-capex.png)

![Normalised boom comparison across cycles](docs/screenshots/15-ai-boom-comparison.png)

- Log-scale compute scatter (model name, org, domain in the tooltip).
- SEC-backed revenue / capex lines for chips and hyperscalers.
- Normalised comparison chart places AI next to prior US-visible booms.

**Controls summary**

| Action | Result |
|--------|--------|
| Hover / focus bubble | Synopsis card + WebGL highlight |
| Click bubble | Enter presentation |
| Scroll | Advance chapters; draw charts |
| Hover chart point / bar | Tooltip (date, value, series, source context) |
| Back / Escape | Return to timeline |

---

## 5. Implementation

**Stack**

- **Svelte 5 + Vite** (`web/`) — UI shell, presentation, charts (SVG).
- **Pure WebGL** (no Three.js / gl-matrix) — starfield + soap spheres.
- **Python research pipeline** (`research/`) — collectors, analysis, export, validation.

**Frontend structure**

```
web/src/
  App.svelte                 # home vs presenting mode
  lib/components/            # Header, Timeline, Synopsis, SpaceCanvas, Presentation, ScrollChart
  lib/webgl/                 # math, geometry, shaders, BubbleScene
  lib/bubbles.js             # bubble metadata + chapter fetch
```

**WebGL notes (Computer Graphics concepts used)**

- Column-major matrices, perspective, look-at, ray–sphere picking.
- Blinn-Phong highlights + fresnel rim + thin-film palette on spheres.
- Two-pass translucent draw (back faces, then front).
- Cubic Bézier drift for stars; spring-driven hover wobble on bubbles.
- Spheres sync to the HTML hit targets via `syncFromDom` (screen ray → z=0 plane).

**Data**

- Chapters/charts load from `exports/{chapter}/*.json` (and `exports/comparison/` when needed).
- Pipeline regenerates everything with `python -m research.pipeline run --chapter all`.
- GitHub Pages builds with `base: /UI-Proj3/` and deploys `web/dist` via Actions.

---

## 6. Use of AI

AI assisted both tracks of the project (see also `docs/research/ai_usage.md`):

**Research**

- Scaffolded collectors, analysis modules, export/validation CLI, and chapter narratives under human direction.
- Did **not** invent financial numbers — values come from public APIs; failed HKEXnews URLs were removed rather than left dead.

**Frontend / WebGL**

- Helped implement and debug Svelte UI, soap-film shaders, starfield motion, chart edge cases (nominal axes, `YYYY-Qn`, log scatter), and Pages deploy.

**Strengths:** fast iteration on boilerplate, shader wiring, and docs.  
**Limits:** narrative copy and timeline details still need human audit against primary sources; design taste and “what feels readable” required repeated human direction.

---

## 7. Future work

- Optional **arrow-key** navigation across bubbles / chapters.
- Deeper **cross-bubble comparison** view using `comparison/normalized_boom_comparison.json`.
- Mobile polish for presentation layout; more chart types if new exports land.
- Portfolio mirror of this repo so the case study stays online if the shared page moves.

---

## 8. Links

| | |
|--|--|
| **Live demo** | https://shivamkgate.github.io/UI-Proj3/ |
| **Source code** | https://github.com/shivamkgate/UI-Proj3 |
| **Research docs** | `docs/research/` (methodology, sources, limitations, AI usage) |
| **Demo video** | https://www.youtube.com/watch?v=hFTIsvyepHM |
