<script>
  import { BUBBLES } from '../bubbles.js'

  let { selectedId = null, onselect = () => {} } = $props()
</script>

<section class="timeline" aria-label="Bubble timeline">
  <div class="rail" aria-hidden="true"></div>

  <ol class="stops">
    {#each BUBBLES as bubble (bubble.id)}
      <li class="stop" class:above={bubble.side === 'above'} class:below={bubble.side === 'below'}>
        <button
          type="button"
          class="bubble"
          class:active={selectedId === bubble.id}
          aria-pressed={selectedId === bubble.id}
          aria-label={`Bubble ${bubble.index}: ${bubble.label}`}
          onclick={() => onselect(bubble.id)}
        >
          <span class="index">{bubble.index}</span>
          <span class="lines" aria-hidden="true">
            <i></i><i></i><i></i>
          </span>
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
    z-index: 2;
    width: min(64rem, calc(100% - 2rem));
    margin: auto 1rem 2rem;
    padding: 5.5rem 0 5.5rem;
  }

  .rail {
    position: absolute;
    left: 4%;
    right: 4%;
    top: 50%;
    height: 1px;
    background: linear-gradient(
      90deg,
      transparent,
      var(--line) 8%,
      var(--line) 92%,
      transparent
    );
  }

  .stops {
    list-style: none;
    margin: 0;
    padding: 0 2%;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.5rem;
    position: relative;
  }

  .stop {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .stop.above {
    justify-content: flex-end;
    transform: translateY(-3.6rem);
  }

  .stop.below {
    justify-content: flex-start;
    transform: translateY(3.6rem);
  }

  .tick {
    position: absolute;
    left: 50%;
    width: 1px;
    height: 1.6rem;
    background: var(--line);
    transform: translateX(-50%);
  }

  .stop.above .tick {
    bottom: -2.4rem;
  }

  .stop.below .tick {
    top: -2.4rem;
  }

  .bubble {
    width: 5.4rem;
    height: 5.4rem;
    border-radius: 50%;
    border: 1px solid var(--bubble-stroke);
    background:
      radial-gradient(circle at 30% 28%, rgba(255, 255, 255, 0.35), transparent 28%),
      radial-gradient(circle at 70% 70%, rgba(155, 140, 255, 0.18), transparent 45%),
      var(--bubble-fill);
    display: grid;
    place-items: center;
    cursor: pointer;
    transition: transform 160ms ease, border-color 160ms ease, box-shadow 160ms ease;
  }

  .bubble:hover,
  .bubble.active {
    transform: scale(1.06);
    border-color: rgba(200, 230, 255, 0.75);
    box-shadow: 0 0 0 1px rgba(155, 140, 255, 0.25), 0 0 24px rgba(109, 255, 176, 0.08);
  }

  .index {
    position: absolute;
    top: 0.55rem;
    font-size: 0.7rem;
    color: var(--text-muted);
  }

  .lines {
    display: grid;
    gap: 0.28rem;
    width: 48%;
  }

  .lines i {
    display: block;
    height: 2px;
    border-radius: 999px;
    background: rgba(232, 238, 248, 0.35);
  }

  .lines i:nth-child(2) {
    width: 78%;
  }

  .lines i:nth-child(3) {
    width: 58%;
  }

  .meta {
    position: absolute;
    display: grid;
    gap: 0.1rem;
    text-align: center;
    width: max-content;
    max-width: 8rem;
  }

  .stop.above .meta {
    bottom: calc(100% + 0.55rem);
  }

  .stop.below .meta {
    top: calc(100% + 0.55rem);
  }

  .meta strong {
    font-size: 0.78rem;
    font-weight: 600;
  }

  .meta small {
    color: var(--text-muted);
    font-size: 0.68rem;
  }

  @media (max-width: 720px) {
    .timeline {
      padding: 4.5rem 0;
    }

    .bubble {
      width: 4.2rem;
      height: 4.2rem;
    }

    .meta {
      max-width: 5.5rem;
    }
  }
</style>
