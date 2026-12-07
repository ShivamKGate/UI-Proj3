<script>
  let { bubble = null } = $props()
</script>

<aside class="panel" class:active={!!bubble} aria-live="polite">
  {#if bubble}
    <p class="kicker">Bubble {bubble.index}</p>
    <h2>{bubble.title ?? bubble.label}</h2>
    <p class="year">{bubble.year}</p>
    {#if bubble.subtitle && bubble.subtitle !== bubble.year}
      <p class="subtitle">{bubble.subtitle}</p>
    {/if}
    <p class="body">{bubble.synopsis}</p>
    {#if bubble.sections?.length}
      <ol class="sections">
        {#each bubble.sections as section (section.id)}
          <li>{section.heading}</li>
        {/each}
      </ol>
    {/if}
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
    opacity: 0.92;
    transform: translateY(0);
    transition:
      transform 320ms cubic-bezier(0.22, 1, 0.36, 1),
      opacity 320ms ease,
      border-color 320ms ease;
  }

  .panel.active {
    opacity: 1;
    border-color: rgba(200, 160, 255, 0.28);
    box-shadow:
      0 0 0 1px rgba(180, 140, 255, 0.12),
      0 18px 40px rgba(60, 20, 100, 0.25);
    animation: popIn 360ms cubic-bezier(0.22, 1, 0.36, 1);
  }

  @keyframes popIn {
    from {
      transform: translateY(6px);
      opacity: 0;
    }
    to {
      transform: translateY(0);
      opacity: 1;
    }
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
    margin: 0.25rem 0 0.2rem;
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  .subtitle {
    margin: 0 0 0.6rem;
    font-size: 0.75rem;
    letter-spacing: 0.02em;
    color: rgba(200, 180, 255, 0.72);
  }

  .body {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.45;
    color: rgba(232, 238, 248, 0.88);
  }

  .sections {
    list-style: decimal inside;
    margin: 0.75rem 0 0;
    padding: 0;
    font-size: 0.78rem;
    line-height: 1.55;
    color: rgba(210, 220, 240, 0.75);
    display: grid;
    gap: 0.1rem;
  }

  .sections li::marker {
    color: rgba(180, 140, 255, 0.7);
    font-size: 0.72rem;
  }

  @media (max-width: 720px) {
    .panel {
      right: 0.75rem;
      bottom: 0.75rem;
      width: min(20rem, calc(100% - 1.5rem));
      padding: 0.75rem 0.85rem 0.9rem;
    }

    h2 {
      font-size: 1rem;
    }

    .body {
      font-size: 0.82rem;
    }

    .sections {
      font-size: 0.72rem;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .panel,
    .panel.active {
      animation: none;
      transition: none;
    }
  }
</style>
