<script>
  /**
   * Scroll-driven chart. Draws line/area/bar/scatter from a chart.json
   * observations array; the draw animation is driven by the `progress` prop
   * (0..1) from the parent's scroll state.
   *
   * Series values are normalized per-series to [0,1] so wildly different
   * scales (e.g. NASDAQ index vs Fed Funds rate) share a y-axis cleanly.
   */
  let { chart = null, progress = 0 } = $props()

  const SERIES_COLORS = [
    '#b798ff', // purple
    '#6ee0a8', // green
    '#5ec6d6', // cyan
    '#e68bc8', // pink
    '#e6b472', // amber
  ]

  const WIDTH = 800
  const HEIGHT = 220
  const PAD_L = 42
  const PAD_R = 16
  const PAD_T = 22
  const PAD_B = 32
  const MAX_POINTS = 220

  function parseX(x, type) {
    if (type === 'temporal') {
      const t = Date.parse(x)
      return Number.isFinite(t) ? t : null
    }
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

  const seriesData = $derived.by(() => {
    if (!chart) return []
    const xType = chart.x_axis?.type ?? 'temporal'
    const byId = new Map()
    for (const o of chart.observations ?? []) {
      if (o.y == null || !Number.isFinite(o.y)) continue
      const x = parseX(o.x, xType)
      if (x == null) continue
      if (!byId.has(o.series_id)) byId.set(o.series_id, [])
      byId.get(o.series_id).push({ x, y: o.y })
    }
    const meta = (chart.series ?? []).reduce((m, s) => {
      m[s.id] = s
      return m
    }, {})
    const list = []
    let idx = 0
    for (const [id, pts] of byId) {
      pts.sort((a, b) => a.x - b.x)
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
      })
      idx += 1
    }
    return list
  })

  const xDomain = $derived.by(() => {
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
    const [a, b] = xDomain
    return PAD_L + ((x - a) / (b - a)) * (WIDTH - PAD_L - PAD_R)
  }

  function sy(y, s) {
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

  const xType = $derived(chart?.x_axis?.type ?? 'temporal')
  const kind = $derived(chart?.type ?? 'line')

  function fmtTick(x) {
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

  const xTicks = $derived.by(() => {
    const [a, b] = xDomain
    if (!Number.isFinite(a) || !Number.isFinite(b)) return []
    const n = 5
    const out = []
    for (let i = 0; i <= n; i += 1) out.push(a + ((b - a) * i) / n)
    return out
  })

  const draw = $derived(Math.max(0, Math.min(1, progress)))
</script>

<figure class="chart" aria-label={chart?.title ?? 'chart'}>
  {#if chart}
    <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} preserveAspectRatio="xMidYMid meet" role="img">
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
      >{chart.y_axis?.name ?? ''}{chart.y_axis?.unit ? ` (${chart.y_axis.unit})` : ''}</text>

      {#each seriesData as s, i (s.id)}
        {#if kind === 'area_overlay' || (kind === 'line' && s.id === 'drawdown')}
          <path d={areaPath(s)} fill={`url(#grad-${s.id})`} opacity={draw} />
        {/if}

        {#if kind === 'scatter'}
          {#each s.points as p, pi}
            {#if pi / s.points.length <= draw}
              <circle cx={sx(p.x)} cy={sy(p.y, s)} r="2.2" fill={s.color} opacity="0.78" />
            {/if}
          {/each}
        {:else if kind === 'bar'}
          {#each s.points as p, pi}
            {@const w = Math.max(3, (WIDTH - PAD_L - PAD_R) / s.points.length - 2)}
            {@const barH = ((HEIGHT - PAD_T - PAD_B) * ((p.y - s.yMin) / (s.yMax - s.yMin || 1))) * draw}
            <rect
              x={sx(p.x) - w / 2 + (i - (seriesData.length - 1) / 2) * (w / seriesData.length)}
              y={HEIGHT - PAD_B - barH}
              width={w / seriesData.length}
              height={barH}
              fill={s.color}
              opacity="0.85"
            />
          {/each}
        {:else}
          <path
            d={linePath(s)}
            fill="none"
            stroke={s.color}
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            pathLength="1"
            stroke-dasharray="1 1"
            stroke-dashoffset={1 - draw}
            vector-effect="non-scaling-stroke"
          />
        {/if}
      {/each}
    </svg>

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
  {/if}
</figure>

<style>
  .chart {
    margin: 0;
    width: 100%;
    display: grid;
    gap: 0.6rem;
  }

  svg {
    width: 100%;
    height: auto;
    display: block;
    filter: drop-shadow(0 6px 18px rgba(10, 5, 30, 0.45));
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
</style>
