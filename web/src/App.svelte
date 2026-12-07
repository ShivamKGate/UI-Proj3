<script>
  import Header from './lib/components/Header.svelte'
  import SpaceCanvas from './lib/components/SpaceCanvas.svelte'
  import TimelineControls from './lib/components/TimelineControls.svelte'
  import SynopsisPanel from './lib/components/SynopsisPanel.svelte'
  import { BUBBLES } from './lib/bubbles.js'

  let selectedId = $state(null)
  let hoveredId = $state(null)

  const selected = $derived(
    BUBBLES.find((bubble) => bubble.id === selectedId) ?? null,
  )

  function toggleSelect(id) {
    selectedId = selectedId === id ? null : id
  }
</script>

<div class="app-shell">
  <SpaceCanvas />
  <Header />

  <main class="stage">
    <TimelineControls
      {selectedId}
      {hoveredId}
      onselect={toggleSelect}
      onhover={(id) => {
        hoveredId = id
      }}
    />
  </main>

  <SynopsisPanel bubble={selected} />
</div>

<style>
  .app-shell {
    position: relative;
    min-height: 100vh;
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
