<script>
  /**
   * Large soap-film bubble that sits in each sticky section. The bubble is
   * the same visual across every chapter (consistent brand); only its scale
   * and subtle hue-shift respond to scroll progress within a section.
   */
  let { progress = 0, label = '' } = $props()

  const scale = $derived(0.92 + progress * 0.08)
  const rotate = $derived(progress * 10)
</script>

<div class="hero" style={`--p:${progress}; --scale:${scale}; --rot:${rotate}deg`}>
  <div class="halo"></div>
  <div class="bubble">
    <div class="film"></div>
    <div class="shine"></div>
    <div class="rim"></div>
    {#if label}
      <div class="label" aria-hidden="true">{label}</div>
    {/if}
  </div>
</div>

<style>
  .hero {
    position: relative;
    width: min(32rem, 60vw);
    aspect-ratio: 1 / 1;
    pointer-events: none;
    display: grid;
    place-items: center;
  }

  .halo {
    position: absolute;
    inset: -14%;
    border-radius: 50%;
    background:
      radial-gradient(circle at 50% 50%, rgba(170, 120, 255, 0.28), transparent 62%),
      radial-gradient(circle at 60% 40%, rgba(80, 220, 170, 0.14), transparent 70%);
    filter: blur(28px);
    opacity: calc(0.55 + var(--p) * 0.25);
  }

  .bubble {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 1px solid rgba(230, 245, 255, 0.35);
    overflow: hidden;
    isolation: isolate;
    transform: scale(var(--scale)) rotate(var(--rot));
    transition: transform 420ms cubic-bezier(0.22, 1, 0.36, 1);
    box-shadow:
      inset 0 0 0 1px rgba(255, 255, 255, 0.16),
      0 20px 60px rgba(60, 20, 100, 0.45),
      0 0 60px rgba(150, 110, 255, 0.28);
  }

  /* Soap-film oil-slick gradient — same purple/green palette as the WebGL shader. */
  .film {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background:
      radial-gradient(circle at 32% 28%, rgba(255, 255, 255, 0.35) 0%, transparent 32%),
      radial-gradient(circle at 70% 70%, rgba(110, 224, 168, 0.55) 0%, transparent 46%),
      radial-gradient(circle at 70% 28%, rgba(183, 152, 255, 0.55) 0%, transparent 48%),
      radial-gradient(circle at 30% 70%, rgba(230, 139, 200, 0.4) 0%, transparent 52%),
      radial-gradient(circle at 50% 50%, rgba(80, 60, 160, 0.65) 0%, rgba(30, 20, 60, 0.55) 70%);
    mix-blend-mode: screen;
  }

  .shine {
    position: absolute;
    top: 10%;
    left: 14%;
    width: 36%;
    height: 24%;
    border-radius: 50%;
    background: linear-gradient(
      160deg,
      rgba(255, 255, 255, 0.85),
      rgba(255, 255, 255, 0.2) 55%,
      transparent
    );
    filter: blur(3px);
  }

  .rim {
    position: absolute;
    inset: 4%;
    border-radius: 50%;
    border: 1.5px solid transparent;
    background:
      linear-gradient(135deg, rgba(183, 152, 255, 0.55), transparent 40%, rgba(110, 224, 168, 0.45))
      border-box;
    -webkit-mask:
      linear-gradient(#000 0 0) padding-box,
      linear-gradient(#000 0 0);
    mask:
      linear-gradient(#000 0 0) padding-box,
      linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    opacity: 0.9;
  }

  .label {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    font-family: var(--font-display);
    font-size: clamp(2rem, 6vw, 3.6rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    color: rgba(255, 255, 255, 0.9);
    text-shadow: 0 2px 16px rgba(0, 0, 0, 0.6);
    mix-blend-mode: overlay;
  }

  @media (max-width: 720px) {
    .hero {
      width: min(16rem, 70vw);
    }
  }

  @media (prefers-reduced-motion: reduce) {
    .bubble {
      transition: none;
    }
  }
</style>
