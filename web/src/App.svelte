<script>
  import Header from './lib/components/Header.svelte'
  import SpaceCanvas from './lib/components/SpaceCanvas.svelte'
  import TimelineControls from './lib/components/TimelineControls.svelte'
  import SynopsisPanel from './lib/components/SynopsisPanel.svelte'
  import { BUBBLES } from './lib/bubbles.js'

  let selectedId = $state(null)

  const selected = $derived(
    BUBBLES.find((bubble) => bubble.id === selectedId) ?? null,
  )
</script>

<div class="app-shell">
  <SpaceCanvas />
  <Header />

  <main class="stage">
    <TimelineControls
      {selectedId}
      onselect={(id) => {
        selectedId = selectedId === id ? null : id
      }}
    />
  </main>

  <SynopsisPanel bubble={selected} />
</div>

<style>
  .app-shell {
    position: relative;
    min-height: 100vh;
    display: grid;
    grid-template-rows: auto 1fr auto;
  }

  .stage {
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    min-height: 0;
  }
</style>
