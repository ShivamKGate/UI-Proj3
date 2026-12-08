<script>
  import { onMount, onDestroy, tick } from 'svelte'
  import { BubbleScene } from '../webgl/BubbleScene.js'
  import { BUBBLES } from '../bubbles.js'

  let {
    bubbles = BUBBLES,
    selectedId = null,
    hoveredId = null,
    showSpheres = true,
    onhover = () => {},
    onselect = () => {},
  } = $props()

  let canvas
  /** @type {BubbleScene | null} */
  let scene = null
  let failed = $state(false)
  let resizeObserver = null
  let motionMedia = null
  let motionListener = null

  function measureCssBubbles() {
    if (!scene) return
    const nodes = document.querySelectorAll('[data-bubble-id]')
    if (!nodes.length) return
    const centers = []
    nodes.forEach((node) => {
      const id = node.getAttribute('data-bubble-id')
      const rect = node.getBoundingClientRect()
      if (!rect.width) return
      centers.push({
        id,
        clientX: rect.left + rect.width / 2,
        clientY: rect.top + rect.height / 2,
        // Use half the rect width as radius; scale(1.08) hover adds a bit
        // of inflation that we ignore to keep the base alignment stable.
        radiusPx: rect.width / 2,
      })
    })
    scene.syncFromDom(centers)
  }

  async function scheduleMeasure() {
    await tick()
    requestAnimationFrame(measureCssBubbles)
  }

  onMount(() => {
    try {
      scene = new BubbleScene(canvas, {
        onHover: (id) => onhover(id),
        onSelect: (id) => onselect(id),
      })
      scene.start()
    } catch (err) {
      console.error(err)
      failed = true
      document.body.classList.add('no-webgl')
      return
    }

    scheduleMeasure()

    const onResize = () => scheduleMeasure()
    window.addEventListener('resize', onResize)

    const onPointer = (e) => scene?.setPointer(e.clientX, e.clientY)
    const onPointerOut = (e) => {
      if (!e.relatedTarget) scene?.clearPointer()
    }
    window.addEventListener('pointermove', onPointer, { passive: true })
    document.addEventListener('pointerout', onPointerOut)

    resizeObserver = new ResizeObserver(() => measureCssBubbles())
    const timeline = document.querySelector('.timeline')
    if (timeline) resizeObserver.observe(timeline)

    motionMedia = window.matchMedia('(prefers-reduced-motion: reduce)')
    scene.setReducedMotion(motionMedia.matches)
    motionListener = (e) => scene?.setReducedMotion(e.matches)
    motionMedia.addEventListener('change', motionListener)

    return () => {
      window.removeEventListener('resize', onResize)
      window.removeEventListener('pointermove', onPointer)
      document.removeEventListener('pointerout', onPointerOut)
      motionMedia?.removeEventListener('change', motionListener)
    }
  })

  // Re-measure when the bubble list hydrates with chapter data (names/count
  // stay stable, but layout can jiggle if a label wrap changes).
  $effect(() => {
    void bubbles
    scheduleMeasure()
  })

  // Mirror app-state selection/hover into the scene so the shader highlights.
  $effect(() => {
    if (!scene) return
    scene.setSelected(selectedId)
  })

  $effect(() => {
    if (!scene) return
    scene.setUiHovered(hoveredId)
  })

  $effect(() => {
    if (!scene) return
    scene.showSpheres = showSpheres
  })

  onDestroy(() => {
    document.body.classList.remove('no-webgl')
    resizeObserver?.disconnect()
    scene?.destroy()
    scene = null
  })

  function onCanvasMove(e) {
    if (!scene) return
    scene.handlePointerMove(e.clientX, e.clientY)
  }

  function onCanvasLeave() {
    scene?.handlePointerLeave()
  }

  function onCanvasClick(e) {
    if (!scene) return
    const id = scene.pick(e.clientX, e.clientY)
    if (id) onselect(id)
  }
</script>

<div class="space" class:fallback={failed} aria-hidden="true">
  <div class="galaxy">
    <div class="veil"></div>
    <div class="nebula nebula-a"></div>
    <div class="nebula nebula-b"></div>
    <div class="nebula nebula-c"></div>
    <div class="band"></div>
    <div class="nebula nebula-d"></div>
    <div class="dust dust-a"></div>
    <div class="dust dust-b"></div>
    <div class="haze"></div>
  </div>
  <canvas
    bind:this={canvas}
    class="gl"
    onpointermove={onCanvasMove}
    onpointerleave={onCanvasLeave}
    onclick={onCanvasClick}
  ></canvas>
  <div class="wash"></div>
</div>

<style>
  .space {
    position: fixed;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    background:
      radial-gradient(ellipse 90% 60% at 50% -10%, #2a1848 0%, transparent 55%),
      radial-gradient(ellipse 70% 50% at 100% 80%, #14102e 0%, transparent 48%),
      radial-gradient(ellipse 55% 40% at 0% 70%, #1a1238 0%, transparent 52%),
      linear-gradient(165deg, #0a0618 0%, #070512 42%, #08091a 100%);
  }

  .galaxy {
    position: absolute;
    inset: 0;
    pointer-events: none;
  }

  .veil {
    position: absolute;
    inset: 0;
    background:
      radial-gradient(circle at 18% 22%, rgba(140, 90, 220, 0.18), transparent 32%),
      radial-gradient(circle at 78% 18%, rgba(90, 120, 220, 0.12), transparent 28%),
      radial-gradient(circle at 62% 72%, rgba(160, 70, 190, 0.14), transparent 36%),
      radial-gradient(circle at 28% 78%, rgba(50, 160, 170, 0.08), transparent 30%);
  }

  .nebula {
    position: absolute;
    border-radius: 50%;
    filter: blur(42px);
    mix-blend-mode: screen;
    opacity: 0.85;
    will-change: transform, opacity;
  }

  .nebula-a {
    width: min(58vw, 38rem);
    height: min(58vw, 38rem);
    top: -14%;
    left: 4%;
    background:
      radial-gradient(circle at 40% 40%, rgba(190, 120, 255, 0.72), transparent 60%),
      radial-gradient(circle at 70% 60%, rgba(110, 50, 200, 0.45), transparent 70%);
    animation: drift-a 48s ease-in-out infinite alternate;
  }

  .nebula-b {
    width: min(52vw, 34rem);
    height: min(46vw, 30rem);
    right: -8%;
    bottom: 4%;
    background:
      radial-gradient(circle at 45% 45%, rgba(150, 90, 255, 0.55), transparent 58%),
      radial-gradient(circle at 60% 35%, rgba(70, 180, 200, 0.22), transparent 65%);
    animation: drift-b 56s ease-in-out infinite alternate;
  }

  .nebula-c {
    width: min(44vw, 28rem);
    height: min(44vw, 28rem);
    left: 36%;
    top: 24%;
    opacity: 0.55;
    background: radial-gradient(
      circle at 50% 50%,
      rgba(210, 130, 255, 0.48),
      rgba(100, 40, 160, 0.2) 42%,
      transparent 70%
    );
    animation: pulse 22s ease-in-out infinite alternate;
  }

  .nebula-d {
    width: min(40vw, 26rem);
    height: min(34vw, 22rem);
    left: -6%;
    bottom: -8%;
    opacity: 0.6;
    background:
      radial-gradient(circle at 55% 45%, rgba(240, 110, 200, 0.4), transparent 60%),
      radial-gradient(circle at 35% 60%, rgba(60, 190, 200, 0.25), transparent 65%);
    animation: drift-b 64s ease-in-out infinite alternate;
  }

  /* Milky-way style band matching the WebGL star band (y = 0.3x). */
  .band {
    position: absolute;
    left: -20%;
    right: -20%;
    top: 50%;
    height: 34%;
    transform: translateY(-50%) rotate(-16.7deg);
    background:
      radial-gradient(ellipse 50% 50% at 50% 50%, rgba(200, 160, 255, 0.16), transparent 70%),
      radial-gradient(ellipse 22% 40% at 28% 52%, rgba(150, 110, 255, 0.18), transparent 70%),
      radial-gradient(ellipse 18% 36% at 74% 46%, rgba(230, 140, 220, 0.12), transparent 70%);
    filter: blur(28px);
    mix-blend-mode: screen;
  }

  .dust {
    position: absolute;
    inset: -10%;
    opacity: 0.45;
    mix-blend-mode: screen;
  }

  .dust-a {
    background-image:
      radial-gradient(1px 1px at 12% 18%, rgba(230, 210, 255, 0.7), transparent 55%),
      radial-gradient(1.5px 1.5px at 28% 62%, rgba(200, 180, 255, 0.55), transparent 55%),
      radial-gradient(1px 1px at 44% 28%, rgba(255, 255, 255, 0.5), transparent 55%),
      radial-gradient(1px 1px at 61% 74%, rgba(180, 160, 255, 0.45), transparent 55%),
      radial-gradient(1.5px 1.5px at 76% 22%, rgba(220, 200, 255, 0.55), transparent 55%),
      radial-gradient(1px 1px at 88% 58%, rgba(255, 255, 255, 0.4), transparent 55%),
      radial-gradient(1px 1px at 8% 82%, rgba(170, 210, 255, 0.4), transparent 55%),
      radial-gradient(1px 1px at 52% 48%, rgba(210, 180, 255, 0.35), transparent 55%);
    animation: drift-a 70s linear infinite alternate;
  }

  .dust-b {
    opacity: 0.28;
    transform: scale(1.12);
    background-image:
      radial-gradient(1px 1px at 20% 40%, rgba(255, 255, 255, 0.45), transparent 55%),
      radial-gradient(1px 1px at 35% 12%, rgba(200, 170, 255, 0.4), transparent 55%),
      radial-gradient(1.5px 1.5px at 70% 40%, rgba(180, 220, 255, 0.4), transparent 55%),
      radial-gradient(1px 1px at 82% 86%, rgba(220, 190, 255, 0.35), transparent 55%),
      radial-gradient(1px 1px at 48% 88%, rgba(255, 255, 255, 0.3), transparent 55%);
    animation: drift-b 90s linear infinite alternate;
  }

  .haze {
    position: absolute;
    inset: 0;
    background:
      radial-gradient(ellipse 80% 55% at 50% 110%, rgba(40, 20, 70, 0.45), transparent 55%),
      radial-gradient(ellipse 100% 70% at 50% 50%, transparent 40%, rgba(4, 5, 12, 0.55) 100%);
  }

  .gl {
    position: relative;
    z-index: 1;
    display: block;
    width: 100%;
    height: 100%;
    pointer-events: auto;
    cursor: default;
  }

  .wash {
    position: absolute;
    inset: 0;
    z-index: 2;
    pointer-events: none;
    mix-blend-mode: screen;
    opacity: 0.5;
    background:
      radial-gradient(ellipse 55% 40% at 20% 25%, rgba(160, 90, 255, 0.28), transparent 70%),
      radial-gradient(ellipse 50% 35% at 80% 70%, rgba(130, 70, 220, 0.22), transparent 70%),
      radial-gradient(ellipse 40% 30% at 55% 45%, rgba(180, 110, 255, 0.12), transparent 75%);
  }

  .fallback .gl {
    display: none;
  }

  @keyframes drift-a {
    from {
      transform: translate(0, 0) scale(1);
    }
    to {
      transform: translate(3%, 2%) scale(1.06);
    }
  }

  @keyframes drift-b {
    from {
      transform: translate(0, 0) scale(1.04);
    }
    to {
      transform: translate(-3%, -2%) scale(1);
    }
  }

  @keyframes pulse {
    from {
      opacity: 0.22;
      transform: translate(-2%, 1%) scale(0.96);
    }
    to {
      opacity: 0.42;
      transform: translate(2%, -1%) scale(1.08);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .nebula,
    .dust {
      animation: none;
    }
  }
</style>
