<script>
  /**
   * Scroll-driven chart with hover tooltips.
   * Supports temporal (incl. YYYY-Qn), nominal categories, log y-scales,
   * and line / area / bar / scatter types from research chart JSON.
   */
  let { chart = null, progress = 0 } = $props()

  const SERIES_COLORS = [
    '#b798ff',
    '#6ee0a8',
    '#5ec6d6',
    '#e68bc8',
    '#e6b472',
  ]

  const WIDTH = 800
  const HEIGHT = 240
  const PAD_L = 52
  const PAD_R = 18
  const PAD_T = 26
  const PAD_B = 36
  const MAX_POINTS = 260

  let svgEl = $state(null)
  /** @type {null | { x: number, y: number, lines: string[], color: string }} */
  let tip = $state(null)

  function parseTemporal(x) {
    const q = String(x).match(/^(\d{4})-Q([1-4])$/i)
    if (q) return Date.UTC(+q[1], (+q[2] - 1) * 3, 1)
    const t = Date.parse(x)
    return Number.isFinite(t) ? t : null
  }

  function parseNumeric(x) {
    const n = typeof x === 'number' ? x : parseFloat(x)
    return Number.isFinite(n) ? n : null
  }

  function downsample(points, cap) {
    if (points.length <= cap) return points
    const stride = Math.ceil(points.length / cap)
    const out = []
    for (let i = 0; i < points.length; i += stride) out.push(points[i])
    if (out[out.length - 1] !== points[points.length - 1]) {
      out.push(points[points.length - 1])
    }
    return out
  }

  const xType = $derived(chart?.x_axis?.type ?? 'temporal')
  const kind = $derived(chart?.type ?? 'line')
  const logScale = $derived(!!chart?.y_axis?.log_scale)

  const seriesData = $derived.by(() => {
    if (!chart) return []
    const byId = new Map()
    for (const o of chart.observations ?? []) {
      if (o.y == null || !Number.isFinite(o.y)) continue
      if (logScale && o.y <= 0) continue

      let xVal
      let xLabel = o.x
      if (xType === 'nominal') {
        xVal = String(o.x)
        xLabel = String(o.x)
      } else if (xType === 'temporal') {
        xVal = parseTemporal(o.x)
        if (xVal == null) continue
      } else {
        xVal = parseNumeric(o.x)
        if (xVal == null) continue
      }

      if (!byId.has(o.series_id)) byId.set(o.series_id, [])
      byId.get(o.series_id).push({
        x: xVal,
        y: o.y,
        label: o.label ?? null,
        organization: o.organization ?? null,
        domain: o.domain ?? null,
        rawX: xLabel,
      })
    }

    const meta = (chart.series ?? []).reduce((m, s) => {
      m[s.id] = s
      return m
    }, {})

    const list = []
    let idx = 0
    for (const [id, pts] of byId) {
      if (xType === 'nominal') {
        // Keep first-seen category order.
      } else {
        pts.sort((a, b) => a.x - b.x)
      }
      const sampled = downsample(pts, MAX_POINTS)
      const ys = sampled.map((p) => p.y)
      const yMin = Math.min(...ys)
      const yMax = Math.max(...ys)
      list.push({
        id,
        label: meta[id]?.label ?? id,
        unit: meta[id]?.unit ?? '',
        color: SERIES_COLORS[idx % SERIES_COLORS.length],
        points: sampled,
        yMin,
        yMax,
        last: ys[ys.length - 1],
        logScale,
      })
      idx += 1
    }
    return list
  })

  const categories = $derived.by(() => {
    if (xType !== 'nominal') return []
    const seen = []
    for (const s of seriesData) {
      for (const p of s.points) {
        if (!seen.includes(p.x)) seen.push(p.x)
      }
    }
    return seen
  })

  const xDomain = $derived.by(() => {
    if (xType === 'nominal') return [0, Math.max(categories.length - 1, 1)]
    let min = Infinity
    let max = -Infinity
    for (const s of seriesData) {
      for (const p of s.points) {
        if (p.x < min) min = p.x
        if (p.x > max) max = p.x
      }
    }
    if (!Number.isFinite(min) || !Number.isFinite(max) || min === max) return [0, 1]
    return [min, max]
  })

  function sx(x) {
    if (xType === 'nominal') {
      const i = categories.indexOf(x)
      const n = Math.max(categories.length, 1)
      return PAD_L + ((i + 0.5) / n) * (WIDTH - PAD_L - PAD_R)
    }
    const [a, b] = xDomain
    return PAD_L + ((x - a) / (b - a || 1)) * (WIDTH - PAD_L - PAD_R)
  }

  function sy(y, s) {
    if (s.logScale) {
      const lo = Math.log10(Math.max(s.yMin, Number.MIN_VALUE))
      const hi = Math.log10(Math.max(s.yMax, Number.MIN_VALUE))
      const norm = (Math.log10(Math.max(y, Number.MIN_VALUE)) - lo) / (hi - lo || 1)
      return HEIGHT - PAD_B - norm * (HEIGHT - PAD_T - PAD_B)
    }
    const range = s.yMax - s.yMin || 1
    const norm = (y - s.yMin) / range
    return HEIGHT - PAD_B - norm * (HEIGHT - PAD_T - PAD_B)
  }

  function linePath(s) {
    if (!s.points.length) return ''
    let d = ''
    for (let i = 0; i < s.points.length; i += 1) {
      const p = s.points[i]
      d += (i === 0 ? 'M' : 'L') + sx(p.x).toFixed(2) + ',' + sy(p.y, s).toFixed(2)
    }
    return d
  }

  function areaPath(s) {
    if (!s.points.length) return ''
    const base = HEIGHT - PAD_B
    let d = `M${sx(s.points[0].x).toFixed(2)},${base.toFixed(2)}`
    for (const p of s.points) {
      d += ` L${sx(p.x).toFixed(2)},${sy(p.y, s).toFixed(2)}`
    }
    d += ` L${sx(s.points[s.points.length - 1].x).toFixed(2)},${base.toFixed(2)} Z`
    return d
  }

  function fmtTick(x) {
    if (xType === 'nominal') return String(x)
    if (xType === 'temporal') return String(new Date(x).getUTCFullYear())
    return Number(x).toFixed(0)
  }

  function fmtNum(n) {
    if (n == null || !Number.isFinite(n)) return '—'
    const abs = Math.abs(n)
    if (abs >= 1e12) return (n / 1e12).toFixed(1) + 'T'
    if (abs >= 1e9) return (n / 1e9).toFixed(1) + 'B'
    if (abs >= 1e6) return (n / 1e6).toFixed(1) + 'M'
    if (abs >= 1e3) return (n / 1e3).toFixed(1) + 'K'
    if (abs >= 10) return n.toFixed(1)
    return n.toFixed(2)
  }

  function fmtX(p) {
    if (xType === 'nominal') return String(p.rawX ?? p.x)
    if (xType === 'temporal') {
      const d = new Date(p.x)
      return d.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        timeZone: 'UTC',
      })
    }
    return String(p.x)
  }

  const xTicks = $derived.by(() => {
    if (xType === 'nominal') return categories
    const [a, b] = xDomain
    if (!Number.isFinite(a) || !Number.isFinite(b)) return []
    const n = 5
    const out = []
    for (let i = 0; i <= n; i += 1) out.push(a + ((b - a) * i) / n)
    return out
  })

  const draw = $derived(Math.max(0, Math.min(1, progress)))

  function clientToSvg(clientX, clientY) {
    if (!svgEl) return null
    const pt = svgEl.createSVGPoint()
    pt.x = clientX
    pt.y = clientY
    const ctm = svgEl.getScreenCTM()
    if (!ctm) return null
    return pt.matrixTransform(ctm.inverse())
  }

  function onMove(e) {
    const local = clientToSvg(e.clientX, e.clientY)
    if (!local || !seriesData.length) {
      tip = null
      return
    }

    let best = null
    let bestDist = Infinity
    for (const s of seriesData) {
      for (const p of s.points) {
        const px = sx(p.x)
        const py = sy(p.y, s)
        const dx = px - local.x
        const dy = py - local.y
        const d = dx * dx + dy * dy
        if (d < bestDist) {
          bestDist = d
          best = { s, p, px, py }
        }
      }
    }

    // ~28px hit radius in viewBox units
    if (!best || bestDist > 28 * 28) {
      tip = null
      return
    }

    const unit = best.s.unit || chart?.y_axis?.unit || ''
    const lines = []
    if (best.p.label) lines.push(best.p.label)
    lines.push(fmtX(best.p))
    lines.push(`${best.s.label}: ${fmtNum(best.p.y)}${unit ? ' ' + unit : ''}`)
    if (best.p.organization) lines.push(best.p.organization.split(',')[0])
    if (best.p.domain) lines.push(best.p.domain)

    tip = {
      x: Math.min(WIDTH - 8, Math.max(8, best.px)),
      y: Math.max(8, best.py - 10),
      lines,
      color: best.s.color,
    }
  }

  function onLeave() {
    tip = null
  }
</script>

<figure class="chart" aria-label={chart?.title ?? 'chart'}>
  {#if chart && seriesData.length}
    <div class="svg-wrap">
      <svg
        bind:this={svgEl}
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        preserveAspectRatio="xMidYMid meet"
        role="img"
        onpointermove={onMove}
        onpointerleave={onLeave}
      >
        <defs>
          {#each seriesData as s (s.id)}
            <linearGradient id={`grad-${s.id}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color={s.color} stop-opacity="0.3" />
              <stop offset="100%" stop-color={s.color} stop-opacity="0" />
            </linearGradient>
          {/each}
        </defs>

        {#each [0.25, 0.5, 0.75] as t}
          <line
            x1={PAD_L}
            x2={WIDTH - PAD_R}
            y1={PAD_T + t * (HEIGHT - PAD_T - PAD_B)}
            y2={PAD_T + t * (HEIGHT - PAD_T - PAD_B)}
            stroke="rgba(232,238,248,0.08)"
            stroke-width="1"
          />
        {/each}

        <line
          x1={PAD_L}
          x2={WIDTH - PAD_R}
          y1={HEIGHT - PAD_B}
          y2={HEIGHT - PAD_B}
          stroke="rgba(232,238,248,0.28)"
        />
        <line
          x1={PAD_L}
          x2={PAD_L}
          y1={PAD_T}
          y2={HEIGHT - PAD_B}
          stroke="rgba(232,238,248,0.28)"
        />

        {#each xTicks as t}
          <text
            x={sx(t)}
            y={HEIGHT - PAD_B + 18}
            text-anchor="middle"
            fill="rgba(200,210,230,0.55)"
            font-size="11"
          >{fmtTick(t)}</text>
        {/each}

        <text
          x={10}
          y={PAD_T - 10}
          fill="rgba(200,210,230,0.55)"
          font-size="11"
        >{chart.y_axis?.name ?? ''}{chart.y_axis?.unit ? ` (${chart.y_axis.unit})` : ''}{logScale ? ' · log' : ''}</text>

        {#each seriesData as s, i (s.id)}
          {#if kind === 'area_overlay' || (kind === 'line' && s.id === 'drawdown')}
            <path d={areaPath(s)} fill={`url(#grad-${s.id})`} opacity={draw} />
          {/if}

          {#if kind === 'scatter'}
            {#each s.points as p}
              <circle
                cx={sx(p.x)}
                cy={sy(p.y, s)}
                r="4.8"
                fill={s.color}
                fill-opacity={0.35 + 0.5 * draw}
                stroke="rgba(255,255,255,0.35)"
                stroke-width="0.8"
              />
            {/each}
          {:else if kind === 'bar'}
            {#each s.points as p}
              {@const n = Math.max(categories.length || s.points.length, 1)}
              {@const slot = (WIDTH - PAD_L - PAD_R) / n}
              {@const w = Math.max(8, slot * 0.55)}
              {@const barScale = { ...s, yMin: Math.min(s.yMin, 0), yMax: Math.max(s.yMax, 0), logScale: false }}
              {@const zeroY = Math.min(HEIGHT - PAD_B, Math.max(PAD_T, sy(0, barScale)))}
              {@const yVal = sy(p.y, barScale)}
              {@const barTop = Math.min(zeroY, yVal)}
              {@const barH = Math.max(1, Math.abs(zeroY - yVal) * draw)}
              <rect
                x={sx(p.x) - w / 2 + (i - (seriesData.length - 1) / 2) * (w / Math.max(seriesData.length, 1))}
                y={barTop}
                width={w / Math.max(seriesData.length, 1)}
                height={barH}
                fill={s.color}
                opacity="0.88"
                rx="2"
              />
            {/each}
          {:else}
            <path
              d={linePath(s)}
              fill="none"
              stroke={s.color}
              stroke-width="2.25"
              stroke-linecap="round"
              stroke-linejoin="round"
              pathLength="1"
              stroke-dasharray="1 1"
              stroke-dashoffset={1 - draw}
              vector-effect="non-scaling-stroke"
            />
          {/if}
        {/each}

        {#if tip}
          <circle cx={tip.x} cy={tip.y + 10} r="5.5" fill={tip.color} stroke="#fff" stroke-width="1.4" />
        {/if}
      </svg>

      {#if tip}
        <div
          class="tooltip"
          style={`left:${(tip.x / WIDTH) * 100}%; top:${(tip.y / HEIGHT) * 100}%`}
        >
          {#each tip.lines as line, i}
            <p class:strong={i === 0}>{line}</p>
          {/each}
        </div>
      {/if}
    </div>

    <figcaption class="meta">
      <ul class="legend">
        {#each seriesData as s (s.id)}
          <li>
            <span class="swatch" style={`background:${s.color}`}></span>
            <span class="series-label">{s.label}</span>
            <span class="series-last">{fmtNum(s.last)}{s.unit ? ' ' + s.unit : ''}</span>
          </li>
        {/each}
      </ul>
    </figcaption>
  {:else if chart}
    <p class="empty">No plottable observations for this chart.</p>
  {/if}
</figure>

<style>
  .chart {
    margin: 0;
    width: 100%;
    display: grid;
    gap: 0.6rem;
  }

  .svg-wrap {
    position: relative;
  }

  svg {
    width: 100%;
    height: auto;
    display: block;
    filter: drop-shadow(0 6px 18px rgba(10, 5, 30, 0.45));
    cursor: crosshair;
  }

  .tooltip {
    position: absolute;
    transform: translate(-50%, calc(-100% - 12px));
    min-width: 9rem;
    max-width: 16rem;
    padding: 0.55rem 0.7rem;
    border-radius: 0.55rem;
    border: 1px solid rgba(210, 190, 255, 0.28);
    background: rgba(10, 12, 24, 0.92);
    backdrop-filter: blur(12px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35);
    pointer-events: none;
    z-index: 3;
  }

  .tooltip p {
    margin: 0;
    font-size: 0.72rem;
    line-height: 1.35;
    color: rgba(220, 228, 245, 0.82);
  }

  .tooltip p.strong {
    font-weight: 600;
    color: #fff;
    margin-bottom: 0.15rem;
  }

  .meta {
    display: grid;
    gap: 0.5rem;
  }

  .legend {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem 0.9rem;
    font-size: 0.74rem;
    color: rgba(220, 225, 240, 0.78);
  }

  .legend li {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
  }

  .swatch {
    display: inline-block;
    width: 0.6rem;
    height: 0.6rem;
    border-radius: 50%;
    box-shadow: 0 0 8px currentColor;
  }

  .series-label {
    font-weight: 500;
  }

  .series-last {
    color: rgba(180, 195, 220, 0.6);
    font-variant-numeric: tabular-nums;
  }

  .empty {
    margin: 0;
    padding: 1.25rem;
    text-align: center;
    color: rgba(200, 210, 230, 0.55);
    font-size: 0.85rem;
    border: 1px dashed rgba(232, 238, 248, 0.12);
    border-radius: 0.6rem;
  }
</style>
