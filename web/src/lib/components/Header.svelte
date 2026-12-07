<header class="header">
  <h1>BubbleWatch</h1>
  <p class="desc">
    A timeline of 4 bubbles. Each section opens a bubble and synopsis.
  </p>
  <p class="team">
    <span>Shivam Kharangate</span>
    <span>Nipun Chandra</span>
  </p>
</header>

<style>
  .header {
    position: absolute;
    top: 1.25rem;
    left: 1.5rem;
    z-index: 5;
    width: min(22rem, calc(100% - 3rem));
    margin: 0;
    padding: 1rem 1.1rem 1.15rem;
    border: 1px solid rgba(232, 238, 248, 0.12);
    background: rgba(8, 12, 22, 0.55);
    backdrop-filter: blur(10px);
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }

  h1 {
    margin: 0;
    font-family: var(--font-display);
    font-size: clamp(1.45rem, 2.6vw, 1.85rem);
    font-weight: 600;
    letter-spacing: -0.02em;
    line-height: 1.15;
  }

  .desc {
    margin: 0;
    font-size: 0.88rem;
    line-height: 1.45;
    color: rgba(232, 238, 248, 0.88);
  }

  .team {
    margin: 0.15rem 0 0;
    padding-top: 0.55rem;
    border-top: 1px solid rgba(232, 238, 248, 0.1);
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
    font-size: 0.8rem;
    line-height: 1.35;
    color: var(--text-muted);
  }

  @media (max-width: 720px) {
    .header {
      top: 0.75rem;
      left: 0.75rem;
      width: min(18rem, calc(100% - 1.5rem));
      padding: 0.75rem 0.85rem 0.85rem;
    }

    .desc {
      font-size: 0.8rem;
    }

    .team {
      font-size: 0.72rem;
    }
  }
</style>
