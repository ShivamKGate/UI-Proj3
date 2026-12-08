# BubbleWatch Frontend

Svelte + Vite UI with WebGL based graphics.

Live site: https://shivamkgate.github.io/UI-Proj3/

## Run locally

```bash
cd web
npm install
npm run dev
```

`public/exports` is auto-linked to `../data/exports` when Vite starts
(Windows junction or directory symlink). Chapter + chart JSON load relative to
the Vite base path.

Pushes to `main` build and deploy `web/dist` through GitHub Actions. GitHub
Pages must use **GitHub Actions** as its source in the repository settings.

## Done (Shivam + Nipun)

- App shell, translucent header, hover synopsis card, centered timeline
- CSS + WebGL soap bubbles (iridescence, pick, rail sync)
- Click → scroll presentation with stories + charts + hover tooltips
- Research JSON wired (`loadAllChapters`, chart fetch incl. `comparison/`)
- Chart fixes: nominal bars, `YYYY-Qn` dates, log-scale scatter
- Responsive breakpoints + `prefers-reduced-motion`

## Documentation

Class writeup with screenshots: [`../documentation.md`](../documentation.md)

## Still open (showcase)

1. Short demo video (link in `documentation.md`)
2. Optional: arrow-key timeline nav
