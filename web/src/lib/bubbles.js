/**
 * Bubble metadata — the shape timeline uses.
 * Synopsis is a safe fallback shown until the chapter.json is fetched.
 */
export const BUBBLES = [
  {
    id: 'dotcom',
    index: 1,
    label: 'Dot-com',
    year: '1995–2001',
    side: 'below',
    synopsis:
      'Speculative internet valuations expand faster than revenue, then unwind.',
  },
  {
    id: 'housing',
    index: 2,
    label: 'Housing',
    year: '2003–2009',
    side: 'above',
    synopsis:
      'Credit, leverage, and housing prices amplify until the system fractures.',
  },
  {
    id: 'china_property',
    index: 3,
    label: 'China property',
    year: '2015–2024',
    side: 'below',
    synopsis:
      'Developer leverage and property demand collide with policy tightening.',
  },
  {
    id: 'ai',
    index: 4,
    label: 'AI boom',
    year: '2012–now',
    side: 'above',
    synopsis:
      'Compute, capex, and narrative race ahead of proven economic returns.',
  },
]

/** Format the chapter.period as a display string like "1995–2001". */
function formatPeriod(period) {
  if (!period?.start) return null
  const startYear = period.start.slice(0, 4)
  const endYear = period.end ? period.end.slice(0, 4) : 'now'
  return `${startYear}–${endYear}`
}

/**
 * Fetch and merge chapter.json for one bubble. Returns the original bubble
 * unmodified if the fetch fails so the UI stays usable offline.
 */
export async function loadChapter(bubble) {
  try {
    const res = await fetch(
      `${import.meta.env.BASE_URL}exports/${bubble.id}/chapter.json`,
    )
    if (!res.ok) return bubble
    const chapter = await res.json()
    return {
      ...bubble,
      title: chapter.title ?? bubble.label,
      subtitle: chapter.subtitle ?? null,
      year: formatPeriod(chapter.period) ?? bubble.year,
      synopsis: chapter.intro ?? bubble.synopsis,
      sections: chapter.sections ?? [],
      caveats: chapter.caveats ?? [],
    }
  } catch (err) {
    console.warn(`chapter ${bubble.id} failed to load`, err)
    return bubble
  }
}

/** Load all chapters in parallel. */
export function loadAllChapters() {
  return Promise.all(BUBBLES.map(loadChapter))
}
