<script>
  let { bubble = null } = $props()
</script>

<aside class="panel" aria-live="polite">
  {#if bubble}
    <p class="kicker">Bubble {bubble.index}</p>
    <h2>{bubble.label}</h2>
    <p class="year">{bubble.year}</p>
    <p class="body">{bubble.synopsis}</p>
  {:else}
    <p class="kicker">Timeline</p>
    <h2>Select a bubble</h2>
    <p class="body">
      Four economic bubbles sit on one timeline. Choose a section to read its
      synopsis.
    </p>
  {/if}
</aside>

<style>
  .panel {
    position: absolute;
    right: 1.5rem;
    bottom: 1.25rem;
    z-index: 5;
    pointer-events: auto;
    width: min(22rem, calc(100% - 3rem));
    margin: 0;
    padding: 1rem 1.1rem 1.15rem;
    border: 1px solid rgba(232, 238, 248, 0.12);
    background: rgba(8, 12, 22, 0.55);
    backdrop-filter: blur(10px);
  }

  .kicker {
    margin: 0 0 0.35rem;
    font-size: 0.7rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--accent);
  }

  h2 {
    margin: 0;
    font-size: 1.15rem;
    font-weight: 600;
  }

  .year {
    margin: 0.25rem 0 0.7rem;
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  .body {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.45;
    color: rgba(232, 238, 248, 0.88);
  }
</style>
