<script>
  import { onMount, onDestroy } from 'svelte'
  import BubbleHero from './BubbleHero.svelte'
  import ScrollChart from './ScrollChart.svelte'
  import { storyFor } from '../sectionStories.js'

  /**
   * @typedef {{ id: string, heading: string, chart: string }} Section
   */

  let { bubble, onexit = () => {} } = $props()

  let scrollY = $state(0)
  let vh = $state(typeof window !== 'undefined' ? window.innerHeight : 800)

  /** @type {Record<string, any>} */
  let charts = $state({})

  /** @type {HTMLElement[]} */
  let sectionRefs = $state([])
  let endEl = $state(null)
  let endTimer = 0

  const sections = $derived(bubble.sections ?? [])

  /** Scroll progress for a sticky section (0 → 1 across its scroll range). */
  function progressFor(el) {
    if (!el) return 0
    const rect = el.getBoundingClientRect()
    const total = rect.height - vh
    if (total <= 0) return rect.top < 0 ? 1 : 0
    const scrolled = -rect.top
    return Math.max(0, Math.min(1, scrolled / total))
  }

  const sectionProgresses = $derived.by(() => {
    // Reactive on scrollY + vh.
    void scrollY
    void vh
    return sectionRefs.map((el) => progressFor(el))
  })

  /** Overall hero fade — first viewport worth of scroll. */
  const heroFade = $derived(Math.max(0, Math.min(1, scrollY / Math.max(vh * 0.6, 1))))

  async function loadChart(chartId) {
    const exportsBase = `${import.meta.env.BASE_URL}exports`
    const paths = [
      `${exportsBase}/${bubble.id}/${chartId}.json`,
      `${exportsBase}/comparison/${chartId}.json`,
    ]
    for (const path of paths) {
      try {
        const res = await fetch(path)
        if (res.ok) return await res.json()
      } catch {
        // try next path
      }
    }
    return null
  }

  onMount(() => {
    const uniqueCharts = Array.from(new Set(sections.map((s) => s.chart)))
    Promise.all(
      uniqueCharts.map(async (id) => [id, await loadChart(id)]),
    ).then((pairs) => {
      const next = {}
      for (const [id, data] of pairs) next[id] = data
      charts = next
    })

    const onScroll = () => {
      scrollY = window.scrollY
    }
    const onResize = () => {
      vh = window.innerHeight
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('resize', onResize)
    onScroll()
    onResize()

    // Auto-exit when the end card dwells in view for a moment.
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting && e.intersectionRatio > 0.8) {
            clearTimeout(endTimer)
            endTimer = window.setTimeout(() => onexit(), 2500)
          } else {
            clearTimeout(endTimer)
          }
        }
      },
      { threshold: [0, 0.4, 0.8, 1] },
    )
    if (endEl) io.observe(endEl)

    return () => {
      window.removeEventListener('scroll', onScroll)
      window.removeEventListener('resize', onResize)
      clearTimeout(endTimer)
      io.disconnect()
    }
  })

  onDestroy(() => {
    clearTimeout(endTimer)
  })
</script>

<article class="presentation">
  <header class="topbar">
    <button
      type="button"
      class="close"
      onclick={onexit}
      aria-label="Close presentation"
    >
      <span aria-hidden="true">←</span>
      <span>Back</span>
    </button>
    <p class="crumb">
      <span class="bubble-num">Bubble {bubble.index}</span>
      <span>{bubble.label}</span>
    </p>
  </header>

  <section
    class="hero"
    style={`--fade:${1 - heroFade};--rise:${heroFade * -24}px`}
  >
    <p class="eyebrow">Bubble {bubble.index} · {bubble.year}</p>
    <h1>{bubble.title ?? bubble.label}</h1>
    {#if bubble.subtitle && bubble.subtitle !== bubble.year}
      <p class="sub">{bubble.subtitle}</p>
    {/if}
    <p class="intro">{bubble.synopsis}</p>
    <div class="scroll-hint" aria-hidden="true">
      <span>Scroll to see more</span>
      <span class="arrow">↓</span>
    </div>
  </section>

  {#each sections as section, i (section.id)}
    {@const p = sectionProgresses[i] ?? 0}
    {@const fade = Math.min(1, p / 0.18)}
    {@const textOpacity = fade}
    {@const textShift = (1 - fade) * 32}
    {@const story = storyFor(bubble.id, section.id)}
    <div
      class="section"
      class:even={i % 2 === 1}
      bind:this={sectionRefs[i]}
    >
      <div class="sticky">
        <div class="bubble-side" style={`--p:${p}`}>
          <BubbleHero progress={p} label={String(i + 1).padStart(2, '0')} />
        </div>
        <div
          class="content-side"
          style={`--p:${p}; --text-opacity:${textOpacity}; --text-shift:${textShift}px`}
        >
          <p class="section-eyebrow">
            Chapter {i + 1} of {sections.length}
          </p>
          <h2>{section.heading}</h2>
          {#if story}
            <p class="story-headline">{story.headline}</p>
            <p class="story-stat">{story.stat}</p>
          {/if}
          {#if charts[section.chart]}
            <h3 class="chart-title">{charts[section.chart].title}</h3>
            <ScrollChart chart={charts[section.chart]} progress={p} />
          {/if}
          {#if story}
            <p class="story-body">{story.body}</p>
          {:else}
            <p class="story-body">{section.heading}</p>
          {/if}
        </div>
      </div>
    </div>
  {/each}

  <section class="end" bind:this={endEl}>
    <h2>That was <em>{bubble.title ?? bubble.label}</em>.</h2>
    {#if bubble.caveats?.length}
      <ul class="caveats" aria-label="Caveats">
        {#each bubble.caveats as c}
          <li>{c}</li>
        {/each}
      </ul>
    {/if}
    <button type="button" class="return" onclick={onexit}>
      Return to the timeline
    </button>
    <p class="auto">Returning automatically in a moment…</p>
  </section>
</article>

<style>
  .presentation {
    position: relative;
    z-index: 5;
    min-height: 100vh;
    color: var(--text);
  }

  .topbar {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 10;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1rem 1.5rem;
    pointer-events: none;
    background: linear-gradient(180deg, rgba(8, 5, 20, 0.55), transparent);
    backdrop-filter: blur(6px);
  }

  .topbar > * {
    pointer-events: auto;
  }

  .close {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.45rem 0.85rem;
    border: 1px solid rgba(232, 238, 248, 0.2);
    background: rgba(12, 10, 28, 0.55);
    color: inherit;
    font-size: 0.82rem;
    cursor: pointer;
    border-radius: 999px;
    transition:
      transform 180ms ease,
      border-color 180ms ease,
      background 180ms ease;
  }

  .close:hover {
    transform: translateX(-2px);
    border-color: rgba(183, 152, 255, 0.55);
    background: rgba(28, 20, 55, 0.65);
  }

  .crumb {
    margin: 0;
    font-size: 0.78rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: rgba(220, 225, 240, 0.7);
    display: flex;
    gap: 0.75rem;
    align-items: center;
  }

  .bubble-num {
    color: var(--accent);
  }

  .hero {
    min-height: 100vh;
    display: grid;
    place-items: center;
    text-align: center;
    padding: 6rem 1.5rem 4rem;
    transform: translateY(var(--rise, 0));
    opacity: var(--fade, 1);
  }

  .hero h1 {
    font-family: var(--font-display);
    font-size: clamp(2.5rem, 7vw, 5rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    line-height: 1.02;
    margin: 0.4rem 0 0.8rem;
    background: linear-gradient(140deg, #fff 0%, #b798ff 55%, #6ee0a8 110%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    max-width: 22ch;
  }

  .eyebrow {
    margin: 0;
    font-size: 0.78rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: rgba(183, 152, 255, 0.85);
  }

  .sub {
    margin: 0 0 1.5rem;
    font-size: 0.95rem;
    color: rgba(220, 225, 240, 0.6);
    letter-spacing: 0.02em;
  }

  .intro {
    margin: 0;
    font-size: clamp(1rem, 1.6vw, 1.15rem);
    line-height: 1.55;
    max-width: 38rem;
    color: rgba(230, 235, 250, 0.85);
  }

  .scroll-hint {
    margin-top: 3.5rem;
    display: grid;
    gap: 0.4rem;
    justify-items: center;
    font-size: 0.78rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: rgba(220, 225, 240, 0.55);
  }

  .arrow {
    font-size: 1.1rem;
    animation: nudge 1.8s ease-in-out infinite;
  }

  @keyframes nudge {
    0%, 100% { transform: translateY(0); opacity: 0.5; }
    50% { transform: translateY(6px); opacity: 1; }
  }

  .section {
    position: relative;
    height: 160vh;
  }

  .sticky {
    position: sticky;
    top: 0;
    height: 100vh;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
    align-items: center;
    padding: 4.5rem clamp(1.5rem, 4vw, 4rem) 1.5rem;
    box-sizing: border-box;
  }

  .section.even .sticky {
    grid-template-columns: 1fr 1fr;
  }

  .section.even .bubble-side {
    order: 2;
  }

  .bubble-side {
    display: grid;
    place-items: center;
    transform: scale(calc(0.9 + var(--p) * 0.12)) translateY(calc((1 - var(--p)) * 20px));
    transition: transform 240ms cubic-bezier(0.22, 1, 0.36, 1);
  }

  .content-side {
    display: grid;
    gap: 0.75rem;
    max-width: 36rem;
    max-height: calc(100vh - 6rem);
    overflow-y: auto;
    padding-right: 0.35rem;
    transform: translateY(var(--text-shift, 24px));
    opacity: var(--text-opacity, 0);
    transition:
      transform 280ms cubic-bezier(0.22, 1, 0.36, 1),
      opacity 280ms ease;
    scrollbar-width: thin;
    scrollbar-color: rgba(183, 152, 255, 0.4) transparent;
  }

  .content-side::-webkit-scrollbar {
    width: 6px;
  }

  .content-side::-webkit-scrollbar-thumb {
    background: rgba(183, 152, 255, 0.4);
    border-radius: 3px;
  }

  .section-eyebrow {
    margin: 0;
    font-size: 0.74rem;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: rgba(183, 152, 255, 0.78);
  }

  .content-side h2 {
    margin: 0;
    font-family: var(--font-display);
    font-size: clamp(1.4rem, 2.6vw, 2.1rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.1;
  }

  .chart-title {
    margin: 0;
    font-size: 0.8rem;
    font-weight: 500;
    color: rgba(220, 225, 240, 0.72);
    letter-spacing: 0.01em;
  }

  .story-headline {
    margin: 0;
    font-family: var(--font-display);
    font-size: clamp(1.1rem, 1.6vw, 1.3rem);
    font-weight: 600;
    line-height: 1.3;
    letter-spacing: -0.01em;
    background: linear-gradient(120deg, #e8eaff, #b798ff 60%, #6ee0a8);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  .story-stat {
    margin: 0;
    padding: 0.5rem 0.75rem;
    border-left: 2px solid rgba(183, 152, 255, 0.55);
    font-family: var(--font-display);
    font-size: 0.86rem;
    font-weight: 500;
    letter-spacing: 0.01em;
    color: rgba(230, 235, 250, 0.88);
    background: rgba(28, 20, 55, 0.35);
    font-variant-numeric: tabular-nums;
    border-radius: 2px;
  }

  .story-body {
    margin: 0;
    font-size: clamp(0.84rem, 0.95vw, 0.92rem);
    line-height: 1.55;
    color: rgba(224, 230, 248, 0.86);
    max-width: 38rem;
  }

  .end {
    min-height: 100vh;
    display: grid;
    place-items: center;
    text-align: center;
    padding: 6rem 1.5rem;
    gap: 1.5rem;
  }

  .end h2 {
    margin: 0;
    font-family: var(--font-display);
    font-size: clamp(2rem, 5vw, 3.4rem);
    font-weight: 600;
    letter-spacing: -0.03em;
    max-width: 22ch;
  }

  .end em {
    font-style: normal;
    background: linear-gradient(120deg, #b798ff, #6ee0a8);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  .caveats {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    gap: 0.35rem;
    font-size: 0.84rem;
    color: rgba(200, 210, 230, 0.6);
    max-width: 44rem;
    text-align: left;
    border-left: 2px solid rgba(183, 152, 255, 0.35);
    padding-left: 0.85rem;
  }

  .return {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.85rem 1.6rem;
    border-radius: 999px;
    border: 1px solid rgba(183, 152, 255, 0.55);
    background:
      linear-gradient(120deg, rgba(183, 152, 255, 0.28), rgba(110, 224, 168, 0.22));
    color: #fff;
    font-size: 0.95rem;
    font-weight: 500;
    letter-spacing: 0.01em;
    cursor: pointer;
    transition:
      transform 200ms ease,
      box-shadow 200ms ease,
      border-color 200ms ease;
    box-shadow: 0 10px 30px rgba(60, 20, 100, 0.35);
  }

  .return:hover {
    transform: translateY(-2px);
    border-color: rgba(220, 200, 255, 0.85);
    box-shadow: 0 16px 40px rgba(80, 40, 150, 0.5);
  }

  .auto {
    margin: 0;
    font-size: 0.74rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: rgba(200, 210, 230, 0.4);
  }

  @media (max-width: 860px) {
    .sticky {
      grid-template-columns: 1fr;
      padding: 1rem;
      gap: 1rem;
    }

    .section.even .bubble-side {
      order: 0;
    }

    .section {
      height: 200vh;
    }

    .bubble-side {
      transform: scale(calc(0.7 + var(--p) * 0.12));
    }

    .content-side {
      max-width: 100%;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .bubble-side,
    .content-side,
    .hero,
    .return,
    .arrow {
      transition: none;
      animation: none;
    }
  }
</style>
