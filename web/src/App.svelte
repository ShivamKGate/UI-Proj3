<script>
  import { onMount } from 'svelte'
  import Header from './lib/components/Header.svelte'
  import SpaceCanvas from './lib/components/SpaceCanvas.svelte'
  import TimelineControls from './lib/components/TimelineControls.svelte'
  import SynopsisPanel from './lib/components/SynopsisPanel.svelte'
  import Presentation from './lib/components/Presentation.svelte'
  import { BUBBLES, loadAllChapters } from './lib/bubbles.js'

  let bubbles = $state(BUBBLES)
  let selectedId = $state(null)
  let hoveredId = $state(null)
  let mode = $state('home')
  let presentingId = $state(null)

  const selected = $derived(
    bubbles.find((bubble) => bubble.id === selectedId) ?? null,
  )

  const presenting = $derived(
    bubbles.find((bubble) => bubble.id === presentingId) ?? null,
  )

  function previewSelect(id) {
    selectedId = selectedId === id ? null : id
  }

  function setHover(id) {
    hoveredId = id
  }

  function startPresentation(id) {
    const bubble = bubbles.find((b) => b.id === id)
    if (!bubble) return
    presentingId = id
    selectedId = id
    mode = 'presenting'
    document.body.classList.add('presenting')
    window.scrollTo({ top: 0, behavior: 'instant' })
  }

  function endPresentation() {
    mode = 'home'
    presentingId = null
    document.body.classList.remove('presenting')
    window.scrollTo({ top: 0, behavior: 'instant' })
  }

  onMount(async () => {
    const enriched = await loadAllChapters()
    bubbles = enriched

    const onKey = (e) => {
      if (e.key === 'Escape' && mode === 'presenting') endPresentation()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  })
</script>

<div class="app-shell" class:presenting={mode === 'presenting'}>
  <SpaceCanvas
    {bubbles}
    {selectedId}
    {hoveredId}
    showSpheres={mode === 'home'}
    onhover={setHover}
    onselect={startPresentation}
  />

  {#if mode === 'home'}
    <Header />
    <main class="stage">
      <TimelineControls
        {bubbles}
        {selectedId}
        {hoveredId}
        onselect={startPresentation}
        onpreview={previewSelect}
        onhover={setHover}
      />
    </main>
    <SynopsisPanel bubble={selected} />
  {:else if presenting}
    <Presentation bubble={presenting} onexit={endPresentation} />
  {/if}
</div>

<style>
  .app-shell {
    position: relative;
    min-height: 100vh;
  }

  .app-shell.presenting {
    min-height: auto;
  }

  .stage {
    position: absolute;
    inset: 0;
    z-index: 4;
    display: flex;
    align-items: center;
    justify-content: center;
    pointer-events: none;
  }
</style>
