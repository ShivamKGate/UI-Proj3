<script>
  import { BUBBLES } from '../bubbles.js'

  let {
    bubbles = BUBBLES,
    selectedId = null,
    hoveredId = null,
    onselect = () => {},
    onpreview = () => {},
    onhover = () => {},
  } = $props()

  function handleClick(id) {
    // Light up the synopsis immediately, then launch the presentation on the
    // next frame so users briefly see the sphere "catch" before it zooms out.
    onpreview(id)
    requestAnimationFrame(() => onselect(id))
  }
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
          class:active={selectedId === bubble.id}
          class:hovered={hoveredId === bubble.id}
          aria-pressed={selectedId === bubble.id}
          aria-label={`Bubble ${bubble.index}: ${bubble.label}`}
          data-bubble-id={bubble.id}
          onpointerenter={() => onhover(bubble.id)}
          onpointerleave={() => onhover(null)}
          onfocus={() => onhover(bubble.id)}
          onblur={() => onhover(null)}
          onclick={() => handleClick(bubble.id)}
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
    border: 1px solid rgba(230, 245, 255, 0.28);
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
      radial-gradient(circle at 28% 22%, rgba(255, 255, 255, 0.38) 0%, rgba(255, 255, 255, 0.08) 18%, transparent 38%),
      radial-gradient(circle at 72% 76%, rgba(90, 255, 190, 0.1) 0%, transparent 40%),
      radial-gradient(circle at 82% 28%, rgba(190, 120, 255, 0.12) 0%, transparent 38%);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.14),
      0 0 18px rgba(150, 110, 255, 0.18),
      0 0 32px rgba(70, 220, 170, 0.08);
    transition:
      transform 260ms cubic-bezier(0.22, 1, 0.36, 1),
      box-shadow 260ms ease,
      border-color 260ms ease,
      filter 260ms ease;
  }

  .bubble:focus-visible {
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.28),
      0 0 0 3px rgba(190, 150, 255, 0.75),
      0 0 32px rgba(150, 110, 255, 0.4);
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
    border-color: rgba(200, 255, 230, 0.45);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.2),
      0 0 24px rgba(170, 120, 255, 0.3),
      0 0 46px rgba(80, 230, 180, 0.14);
  }

  .bubble.active {
    border-color: rgba(230, 255, 245, 0.65);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.26),
      0 0 30px rgba(180, 130, 255, 0.36),
      0 0 54px rgba(90, 235, 185, 0.18);
  }

  .shine {
    position: absolute;
    top: 14%;
    left: 18%;
    width: 30%;
    height: 20%;
    border-radius: 50%;
    background: linear-gradient(
      160deg,
      rgba(255, 255, 255, 0.5),
      rgba(255, 255, 255, 0.08) 55%,
      transparent
    );
    filter: blur(0.5px);
    pointer-events: none;
    opacity: 0.7;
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

    .stops {
      padding: 0 2%;
      gap: 0.4rem;
    }

    .bubble {
      width: 4.4rem;
      height: 4.4rem;
    }

    .stop.above .bubble {
      bottom: calc(50% + 0.9rem);
    }

    .stop.below .bubble {
      top: calc(50% + 0.9rem);
    }

    .tick {
      height: 0.9rem;
    }

    .stop.above .meta {
      bottom: calc(50% + 0.9rem + 4.4rem + 0.4rem);
    }

    .stop.below .meta {
      top: calc(50% + 0.9rem + 4.4rem + 0.4rem);
    }

    .meta {
      max-width: 4.8rem;
    }

    .meta strong {
      font-size: 0.72rem;
    }

    .meta small {
      font-size: 0.64rem;
    }

    .index {
      font-size: 0.8rem;
    }
  }

  @media (max-width: 480px) {
    .timeline {
      height: 13rem;
    }

    .bubble {
      width: 3.6rem;
      height: 3.6rem;
    }

    .stop.above .bubble {
      bottom: calc(50% + 0.75rem);
    }

    .stop.below .bubble {
      top: calc(50% + 0.75rem);
    }

    .stop.above .meta {
      bottom: calc(50% + 0.75rem + 3.6rem + 0.35rem);
    }

    .stop.below .meta {
      top: calc(50% + 0.75rem + 3.6rem + 0.35rem);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .bubble,
    .stop.above .bubble:hover,
    .stop.above .bubble.hovered,
    .stop.above .bubble.active,
    .stop.below .bubble:hover,
    .stop.below .bubble.hovered,
    .stop.below .bubble.active {
      transition: none;
      transform: translateX(-50%);
    }
  }
</style>
