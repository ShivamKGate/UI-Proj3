<header class="header">
  <h1>BubbleWatch</h1>
  <p class="desc">
    A timeline of four economic bubbles. Hover a bubble for a synopsis, click to explore its story.
  </p>
  <p class="team">
    <span>Shivam Kharangate</span>
    <span>Nipun Chandra</span>
  </p>
</header>

<style>
  .header {
    position: absolute;
    top: 1.1rem;
    left: 1.25rem;
    z-index: 5;
    width: min(22rem, calc(100% - 2.5rem));
    margin: 0;
    padding: 1rem 1.2rem 1rem;
    border: 1px solid rgba(225, 215, 255, 0.14);
    border-radius: 1.1rem;
    background:
      linear-gradient(160deg, rgba(255, 255, 255, 0.06), rgba(255, 255, 255, 0.015) 60%),
      rgba(14, 12, 30, 0.32);
    backdrop-filter: blur(20px) saturate(1.3);
    -webkit-backdrop-filter: blur(20px) saturate(1.3);
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.08),
      0 20px 44px rgba(10, 4, 30, 0.3);
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
  }

  h1 {
    margin: 0;
    font-family: var(--font-display);
    font-size: clamp(1.7rem, 2.8vw, 2.1rem);
    font-weight: 500;
    letter-spacing: -0.025em;
    line-height: 1.05;
    background: linear-gradient(115deg, #ffffff 30%, #dccbff 75%, #a9f0d8 115%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }

  .desc {
    margin: 0;
    font-size: 0.84rem;
    font-weight: 400;
    line-height: 1.55;
    color: rgba(226, 230, 244, 0.74);
  }

  .team {
    margin: 0.15rem 0 0;
    padding-top: 0.65rem;
    border-top: 1px solid rgba(225, 215, 255, 0.1);
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
    font-family: var(--font-display);
    font-size: 0.82rem;
    font-weight: 400;
    letter-spacing: 0.02em;
    line-height: 1.35;
    color: rgba(200, 196, 225, 0.8);
  }

  @media (max-width: 720px) {
    .header {
      top: 0.75rem;
      left: 0.75rem;
      width: min(18.5rem, calc(100% - 1.5rem));
      padding: 0.85rem 0.95rem 0.9rem;
      border-radius: 0.9rem;
    }

    .desc {
      font-size: 0.78rem;
    }

    .team {
      font-size: 0.74rem;
    }
  }
</style>
