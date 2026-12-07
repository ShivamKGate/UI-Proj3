<script>
  import { BUBBLES } from '../bubbles.js'

  let {
    selectedId = null,
    hoveredId = null,
    onselect = () => {},
    onhover = () => {},
  } = $props()
</script>

<section class="timeline" aria-label="Bubble timeline">
  <div class="rail" aria-hidden="true"></div>

  <ol class="stops">
    {#each BUBBLES as bubble (bubble.id)}
      <li
        class="stop"
        class:above={bubble.side === 'above'}
        class:below={bubble.side === 'below'}
        class:hot={hoveredId === bubble.id || selectedId === bubble.id}
      >
        <button
          type="button"
          class="bubble"
          class:active={selectedId === bubble.id}
          class:hovered={hoveredId === bubble.id}
          aria-pressed={selectedId === bubble.id}
          aria-label={`Bubble ${bubble.index}: ${bubble.label}`}
          onpointerenter={() => onhover(bubble.id)}
          onpointerleave={() => onhover(null)}
          onclick={() => onselect(bubble.id)}
        >
          <span class="shine" aria-hidden="true"></span>
          <span class="rim" aria-hidden="true"></span>
          <span class="index">{bubble.index}</span>
        </button>
        <span class="tick" aria-hidden="true"></span>
        <span class="meta">
          <strong>{bubble.label}</strong>
          <small>{bubble.year}</small>
        </span>
      </li>
    {/each}
  </ol>
</section>

<style>
  .timeline {
    position: relative;
    width: min(68rem, calc(100% - 2rem));
    height: 17rem;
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
      rgba(232, 238, 248, 0.38) 12%,
      rgba(232, 238, 248, 0.38) 88%,
      transparent 100%
    );
  }

  .stops {
    list-style: none;
    margin: 0;
    padding: 0 4%;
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

  /* bubble sits above or below the centered rail */
  .stop.above .bubble {
    position: absolute;
    left: 50%;
    bottom: calc(50% + 1.35rem);
    transform: translateX(-50%);
  }

  .stop.below .bubble {
    position: absolute;
    left: 50%;
    top: calc(50% + 1.35rem);
    transform: translateX(-50%);
  }

  .tick {
    position: absolute;
    left: 50%;
    width: 1px;
    height: 1.35rem;
    background: rgba(232, 238, 248, 0.4);
    transform: translateX(-50%);
    transition: background 160ms ease;
  }

  .stop.above .tick {
    bottom: 50%;
  }

  .stop.below .tick {
    top: 50%;
  }

  .stop.hot .tick {
    background: rgba(210, 235, 255, 0.85);
  }

  .bubble {
    width: 6.75rem;
    height: 6.75rem;
    border-radius: 50%;
    border: 1px solid rgba(230, 245, 255, 0.45);
    padding: 0;
    margin: 0;
    cursor: pointer;
    pointer-events: auto;
    isolation: isolate;
    overflow: visible;
    outline: none;
    appearance: none;
    -webkit-appearance: none;
    background:
      radial-gradient(circle at 28% 22%, rgba(255, 255, 255, 0.7) 0%, rgba(255, 255, 255, 0.18) 14%, transparent 34%),
      radial-gradient(circle at 72% 76%, rgba(90, 255, 190, 0.38) 0%, transparent 36%),
      radial-gradient(circle at 82% 28%, rgba(190, 120, 255, 0.4) 0%, transparent 34%),
      radial-gradient(circle at 45% 55%, rgba(140, 200, 255, 0.06) 0%, rgba(120, 80, 200, 0.05) 45%, transparent 70%);
    backdrop-filter: blur(2px);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.18),
      inset 0 -14px 28px rgba(70, 230, 170, 0.16),
      inset 0 16px 30px rgba(170, 120, 255, 0.18),
      0 0 0 1px rgba(160, 120, 255, 0.12),
      0 0 22px rgba(150, 110, 255, 0.22),
      0 0 42px rgba(70, 220, 170, 0.12);
    transition:
      transform 180ms ease,
      box-shadow 180ms ease,
      border-color 180ms ease,
      filter 180ms ease;
  }

  .bubble:focus-visible {
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.22),
      0 0 0 2px rgba(180, 140, 255, 0.55),
      0 0 28px rgba(150, 110, 255, 0.3);
  }

  .stop.above .bubble:hover,
  .stop.above .bubble.hovered,
  .stop.above .bubble.active {
    transform: translateX(-50%) scale(1.08);
  }

  .stop.below .bubble:hover,
  .stop.below .bubble.hovered,
  .stop.below .bubble.active {
    transform: translateX(-50%) scale(1.08);
  }

  .bubble:hover,
  .bubble.hovered {
    border-color: rgba(200, 255, 230, 0.65);
    filter: saturate(1.2);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.28),
      inset 0 -16px 32px rgba(90, 255, 190, 0.24),
      inset 0 18px 34px rgba(190, 130, 255, 0.26),
      0 0 28px rgba(170, 120, 255, 0.34),
      0 0 52px rgba(80, 230, 180, 0.18);
  }

  .bubble.active {
    border-color: rgba(230, 255, 245, 0.8);
    filter: saturate(1.28) brightness(1.05);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.32),
      inset 0 -18px 34px rgba(100, 255, 200, 0.28),
      inset 0 20px 36px rgba(200, 140, 255, 0.3),
      0 0 32px rgba(180, 130, 255, 0.4),
      0 0 60px rgba(90, 235, 185, 0.22);
  }

  .shine {
    position: absolute;
    top: 14%;
    left: 18%;
    width: 34%;
    height: 22%;
    border-radius: 50%;
    background: linear-gradient(
      160deg,
      rgba(255, 255, 255, 0.75),
      rgba(255, 255, 255, 0.15) 55%,
      transparent
    );
    filter: blur(0.5px);
    pointer-events: none;
  }

  .rim {
    position: absolute;
    inset: 6%;
    border-radius: 50%;
    border: 1px solid transparent;
    background:
      linear-gradient(135deg, rgba(190, 130, 255, 0.45), transparent 40%, rgba(90, 240, 190, 0.35))
      border-box;
    -webkit-mask:
      linear-gradient(#000 0 0) padding-box,
      linear-gradient(#000 0 0);
    mask:
      linear-gradient(#000 0 0) padding-box,
      linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    opacity: 0.85;
    pointer-events: none;
  }

  .index {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    font-size: 0.95rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    color: rgba(245, 248, 255, 0.92);
    text-shadow: 0 1px 10px rgba(0, 0, 0, 0.55);
  }

  .meta {
    position: absolute;
    left: 50%;
    display: grid;
    gap: 0.12rem;
    text-align: center;
    width: max-content;
    max-width: 8.5rem;
    transform: translateX(-50%);
    transition: color 160ms ease;
  }

  .stop.above .meta {
    bottom: calc(50% + 1.35rem + 6.75rem + 0.45rem);
  }

  .stop.below .meta {
    top: calc(50% + 1.35rem + 6.75rem + 0.45rem);
  }

  .stop.hot .meta strong {
    color: #fff;
  }

  .meta strong {
    font-size: 0.8rem;
    font-weight: 600;
  }

  .meta small {
    color: var(--text-muted);
    font-size: 0.7rem;
  }

  @media (max-width: 720px) {
    .timeline {
      height: 15rem;
    }

    .bubble {
      width: 5rem;
      height: 5rem;
    }

    .stop.above .bubble {
      bottom: calc(50% + 1.1rem);
    }

    .stop.below .bubble {
      top: calc(50% + 1.1rem);
    }

    .tick {
      height: 1.1rem;
    }

    .stop.above .meta {
      bottom: calc(50% + 1.1rem + 5rem + 0.4rem);
    }

    .stop.below .meta {
      top: calc(50% + 1.1rem + 5rem + 0.4rem);
    }

    .meta {
      max-width: 5.5rem;
    }
  }
</style>
