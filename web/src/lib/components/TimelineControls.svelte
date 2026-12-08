<script>
  import { BUBBLES } from '../bubbles.js'
  import SynopsisPanel from './SynopsisPanel.svelte'

  let {
    bubbles = BUBBLES,
    selectedId = null,
    hoveredId = null,
    onselect = () => {},
    onhover = () => {},
  } = $props()
</script>

<section class="timeline" aria-label="Bubble timeline">
  <div class="rail" aria-hidden="true"></div>

  <ol class="stops">
    {#each bubbles as bubble (bubble.id)}
      <li
        class="stop"
        class:above={bubble.side === 'above'}
        class:below={bubble.side === 'below'}
        class:hot={hoveredId === bubble.id || selectedId === bubble.id}
      >
        <button
          type="button"
          class="bubble"
          aria-pressed={selectedId === bubble.id}
          aria-label={`Bubble ${bubble.index}: ${bubble.label}`}
          data-bubble-id={bubble.id}
          onpointerenter={() => onhover(bubble.id)}
          onpointerleave={() => onhover(null)}
          onfocus={() => onhover(bubble.id)}
          onblur={() => onhover(null)}
          onclick={() => onselect(bubble.id)}
        >
          <span class="index">{bubble.index}</span>
        </button>
        <span class="tick" aria-hidden="true"></span>
        <span class="meta">
          <strong>{bubble.label}</strong>
          <small>{bubble.year}</small>
        </span>

        {#if hoveredId === bubble.id}
          <div class="card-slot">
            <SynopsisPanel
              {bubble}
              placement={bubble.side === 'below' ? 'above' : 'below'}
            />
          </div>
        {/if}
      </li>
    {/each}
  </ol>
</section>

<style>
  .timeline {
    position: relative;
    width: min(72rem, calc(100% - 1.5rem));
    height: 22rem;
    margin: 0 auto;
    pointer-events: none;
  }

  .rail {
    position: absolute;
    left: 0;
    right: 0;
    top: 50%;
    height: 1px;
    transform: translateY(-50%);
    background: linear-gradient(
      90deg,
      transparent 0%,
      rgba(232, 238, 248, 0.34) 10%,
      rgba(232, 238, 248, 0.34) 90%,
      transparent 100%
    );
  }

  .stops {
    list-style: none;
    margin: 0;
    padding: 0 3%;
    height: 100%;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.75rem;
    position: relative;
  }

  .stop {
    position: relative;
    height: 100%;
  }

  .stop.above .bubble {
    position: absolute;
    left: 50%;
    bottom: calc(50% + 1.55rem);
    transform: translateX(-50%);
  }

  .stop.below .bubble {
    position: absolute;
    left: 50%;
    top: calc(50% + 1.55rem);
    transform: translateX(-50%);
  }

  .tick {
    position: absolute;
    left: 50%;
    width: 1px;
    height: 1.55rem;
    background: rgba(232, 238, 248, 0.36);
    transform: translateX(-50%);
    transition: background 200ms ease;
  }

  .stop.above .tick {
    bottom: 50%;
  }

  .stop.below .tick {
    top: 50%;
  }

  .stop.hot .tick {
    background: rgba(220, 210, 255, 0.85);
  }

  .bubble {
    --size: 9.25rem;
    width: var(--size);
    height: var(--size);
    border-radius: 50%;
    border: 0;
    padding: 0;
    margin: 0;
    background: transparent;
    cursor: pointer;
    pointer-events: auto;
    outline: none;
    appearance: none;
    -webkit-appearance: none;
  }

  .bubble:focus-visible {
    box-shadow: 0 0 0 2px rgba(200, 170, 255, 0.7);
  }

  .index {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    font-family: var(--font-display);
    font-size: 1.35rem;
    font-weight: 300;
    letter-spacing: 0.04em;
    color: rgba(245, 242, 255, 0.78);
    text-shadow: 0 0 18px rgba(170, 130, 255, 0.55);
    transition:
      color 220ms ease,
      transform 320ms cubic-bezier(0.34, 1.56, 0.64, 1);
  }

  .stop.hot .index {
    color: #fff;
    transform: scale(1.08);
  }

  /* Soap-bubble look only when WebGL is unavailable. */
  :global(body.no-webgl) .bubble {
    border: 1px solid rgba(235, 245, 255, 0.35);
    background:
      radial-gradient(circle at 30% 24%, rgba(255, 255, 255, 0.55) 0%, transparent 30%),
      radial-gradient(circle at 70% 78%, rgba(80, 255, 190, 0.22) 0%, transparent 40%),
      radial-gradient(circle at 82% 30%, rgba(190, 120, 255, 0.28) 0%, transparent 36%);
    box-shadow: inset 0 0 24px rgba(170, 120, 255, 0.2);
  }

  .meta {
    position: absolute;
    left: 50%;
    display: grid;
    gap: 0.15rem;
    text-align: center;
    width: max-content;
    max-width: 9rem;
    transform: translateX(-50%);
  }

  .stop.above .meta {
    bottom: calc(50% + 1.55rem + 9.25rem + 0.6rem);
  }

  .stop.below .meta {
    top: calc(50% + 1.55rem + 9.25rem + 0.6rem);
  }

  .meta strong {
    font-family: var(--font-display);
    font-size: 0.9rem;
    font-weight: 500;
    letter-spacing: 0.01em;
    color: rgba(240, 238, 250, 0.88);
    transition: color 200ms ease;
  }

  .stop.hot .meta strong {
    color: #fff;
  }

  .meta small {
    color: var(--text-muted);
    font-size: 0.72rem;
    letter-spacing: 0.06em;
  }

  /* Hover card sits in the empty half of the column, across the rail. */
  .card-slot {
    position: absolute;
    left: 50%;
    z-index: 6;
    width: min(17.5rem, calc(100% + 3rem));
    transform: translateX(-50%);
    pointer-events: none;
  }

  .stop.below .card-slot {
    bottom: calc(50% + 0.8rem);
  }

  .stop.above .card-slot {
    top: calc(50% + 0.8rem);
  }

  @media (max-width: 900px) {
    .timeline {
      height: 19rem;
    }

    .bubble {
      --size: 7.5rem;
    }

    .stop.above .meta {
      bottom: calc(50% + 1.55rem + 7.5rem + 0.5rem);
    }

    .stop.below .meta {
      top: calc(50% + 1.55rem + 7.5rem + 0.5rem);
    }
  }

  @media (max-width: 720px) {
    .timeline {
      height: 16rem;
    }

    .bubble {
      --size: 5.4rem;
    }

    .index {
      font-size: 1rem;
    }

    .stop.above .bubble {
      bottom: calc(50% + 1rem);
    }

    .stop.below .bubble {
      top: calc(50% + 1rem);
    }

    .tick {
      height: 1rem;
    }

    .stop.above .meta {
      bottom: calc(50% + 1rem + 5.4rem + 0.4rem);
    }

    .stop.below .meta {
      top: calc(50% + 1rem + 5.4rem + 0.4rem);
    }

    .meta {
      max-width: 5rem;
    }

    .meta strong {
      font-size: 0.72rem;
    }

    .stop.above .card-slot,
    .stop.below .card-slot {
      position: fixed;
      top: auto;
      bottom: 0.85rem;
      width: calc(100% - 1.5rem);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .index {
      transition: none;
    }
  }
</style>
