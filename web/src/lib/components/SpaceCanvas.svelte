<script>
</script>

<div class="space" aria-hidden="true">
  <div class="glow glow-a"></div>
  <div class="glow glow-b"></div>
  <div class="stars stars-a"></div>
  <div class="stars stars-b"></div>
</div>

<style>
  .space {
    position: absolute;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    background:
      radial-gradient(ellipse 80% 50% at 50% 0%, #152038 0%, transparent 55%),
      radial-gradient(ellipse 60% 40% at 80% 80%, #101828 0%, transparent 50%),
      linear-gradient(180deg, #070b16 0%, #05070f 100%);
  }

  .glow {
    position: absolute;
    border-radius: 50%;
    filter: blur(60px);
    opacity: 0.35;
  }

  .glow-a {
    width: 28rem;
    height: 28rem;
    top: -8rem;
    left: 15%;
    background: rgba(120, 90, 255, 0.25);
  }

  .glow-b {
    width: 22rem;
    height: 22rem;
    bottom: -6rem;
    right: 10%;
    background: rgba(60, 180, 140, 0.18);
  }

  .stars {
    position: absolute;
    inset: 0;
    background-image:
      radial-gradient(1px 1px at 10% 20%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 30% 70%, #fff 50%, transparent 51%),
      radial-gradient(1.5px 1.5px at 55% 30%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 70% 60%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 85% 15%, #fff 50%, transparent 51%),
      radial-gradient(1.5px 1.5px at 15% 85%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 45% 50%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 92% 78%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 5% 45%, #fff 50%, transparent 51%),
      radial-gradient(1px 1px at 62% 88%, #fff 50%, transparent 51%);
    opacity: 0.7;
  }

  .stars-b {
    transform: scale(1.15) translate(2%, -3%);
    opacity: 0.35;
    animation: drift 40s linear infinite;
  }

  @keyframes drift {
    from {
      transform: scale(1.15) translate(0, 0);
    }
    to {
      transform: scale(1.15) translate(-2%, 1%);
    }
  }
</style>
