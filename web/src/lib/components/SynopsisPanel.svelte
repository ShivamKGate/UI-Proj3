<script>
  /** placement: which side of the rail the card sits on */
  let { bubble, placement = 'above' } = $props()
</script>

<aside class="card" class:below={placement === 'below'} aria-live="polite">
  <div class="top">
    <span class="kicker">Bubble {bubble.index}</span>
    <span class="year">{bubble.year}</span>
  </div>
  <h3>{bubble.title ?? bubble.label}</h3>
  <p class="body">{bubble.synopsis}</p>
  <p class="hint">Click to open the story</p>
  <span class="caret" aria-hidden="true"></span>
</aside>

<style>
  .card {
    position: relative;
    margin: 0;
    padding: 0.95rem 1.05rem 1rem;
    border: 1px solid rgba(220, 205, 255, 0.2);
    border-radius: 0.9rem;
    background:
      linear-gradient(160deg, rgba(40, 28, 72, 0.62), rgba(12, 12, 28, 0.5)),
      rgba(8, 10, 22, 0.4);
    backdrop-filter: blur(16px) saturate(1.2);
    -webkit-backdrop-filter: blur(16px) saturate(1.2);
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.07),
      0 18px 40px rgba(20, 8, 50, 0.4);
    transform-origin: 50% 100%;
    animation: pop-up 320ms cubic-bezier(0.22, 1, 0.36, 1);
  }

  .card.below {
    transform-origin: 50% 0%;
    animation-name: pop-down;
  }

  @keyframes pop-up {
    from {
      opacity: 0;
      transform: translateY(10px) scale(0.96);
    }
    to {
      opacity: 1;
      transform: none;
    }
  }

  @keyframes pop-down {
    from {
      opacity: 0;
      transform: translateY(-10px) scale(0.96);
    }
    to {
      opacity: 1;
      transform: none;
    }
  }

  .top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.75rem;
    margin-bottom: 0.35rem;
  }

  .kicker {
    font-size: 0.64rem;
    font-weight: 500;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #c9b2ff;
  }

  .year {
    font-size: 0.72rem;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
  }

  h3 {
    margin: 0 0 0.4rem;
    font-family: var(--font-display);
    font-size: 1.12rem;
    font-weight: 500;
    letter-spacing: -0.01em;
    line-height: 1.25;
  }

  .body {
    margin: 0;
    font-size: 0.82rem;
    line-height: 1.5;
    color: rgba(228, 232, 245, 0.82);
    display: -webkit-box;
    -webkit-line-clamp: 3;
    line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .hint {
    margin: 0.6rem 0 0;
    font-size: 0.68rem;
    letter-spacing: 0.04em;
    color: rgba(160, 225, 205, 0.72);
  }

  .caret {
    position: absolute;
    left: 50%;
    bottom: -6px;
    width: 10px;
    height: 10px;
    background: rgba(22, 18, 44, 0.9);
    border-right: 1px solid rgba(220, 205, 255, 0.2);
    border-bottom: 1px solid rgba(220, 205, 255, 0.2);
    transform: translateX(-50%) rotate(45deg);
  }

  .card.below .caret {
    top: -6px;
    bottom: auto;
    transform: translateX(-50%) rotate(225deg);
  }

  @media (max-width: 720px) {
    .caret {
      display: none;
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .card {
      animation: none;
    }
  }
</style>
