/**
 * Narrative paragraphs for each presentation section, replacing the data
 * charts. Each entry answers what the data showed, what caused it, what
 * followed, and the context around it. Sourced from docs/research/*.md.
 */

export const SECTION_STORIES = {
  dotcom: {
    formation: {
      headline: 'A commercial internet meets cheap money',
      stat: 'NASDAQ 1,052 → 5,048 (1995–2000)',
      body: `In January 1995 the NASDAQ Composite sat at 1,052. Netscape's IPO that August proved a pre-profit "internet" company could clear the public market, the 1996 Telecommunications Act unleashed telecom and ISP build-out, and the 10-year Treasury yield fell from 7.9% in 1995 to 4.5% by late 1998. A falling discount rate met a story about a new medium — and index arithmetic did the rest. Over five years the NASDAQ rose nearly ninefold against a Fed funds rate that stayed between 4.75% and 6.5%, the first clear sign that monetary conditions were loose enough to finance a narrative on their own.`,
    },
    expansion: {
      headline: 'Capital rushes in faster than revenue',
      stat: '$55bn of VC in 1999 · avg day-one IPO pop > 70%',
      body: `When LTCM nearly failed in autumn 1998, three consecutive Fed cuts — the "Greenspan put" — poured into an already-euphoric market. From October 1998 the NASDAQ rose about 85% in 17 months. Venture capital raised a record $55bn in 1999, underwriting desks competed to bring internet companies public, and the average first-day pop on 1999 IPOs exceeded 70%. Stock-financed M&A let acquirers pay with paper; employee stock options moved compensation off the income statement; NYSE margin debt climbed from $110bn at end-1998 to $278bn by March 2000. Revenue growth at the headline names — Amazon, Cisco, Intel, Yahoo — was real, but the multiple paid per dollar of that revenue is what told the story.`,
    },
    warning: {
      headline: 'Volatility rose before price did',
      stat: 'Barron\'s "Burning Up" (20 Mar 2000) · 51 dot-coms with < 12 months of cash',
      body: `Four years before the top, Alan Greenspan called it "irrational exuberance" (5 Dec 1996). The framing was right; the timing was premature, which is why it was ignored. Closer to the peak the signals got louder: rolling NASDAQ volatility stepped up through 1999, day-trader participation surged (margin at TD Waterhouse and E*TRADE grew sevenfold from 1997 to 1999), and cash-burn disclosures at Pets.com, Webvan and drkoop.com showed SG&A running at more than 5× revenue. Barron's "Burning Up" cover on 20 March 2000 catalogued 51 dot-coms with less than 12 months of cash. The IPO cohort of 1999 had negative aggregate earnings — a classic marker of growth-at-any-price capital allocation.`,
    },
    collapse: {
      headline: 'A −77.9% retrace over 31 months',
      stat: 'Peak 10 Mar 2000 · trough 09 Oct 2002 · $5tn of market cap erased',
      body: `On 16 May 2000 the Fed hiked a final 50 bps to 6.50% and the discount rate assumption underneath every growth story moved against it. The earnings cycle through 2001 revealed systematic revenue mis-recognition — WorldCom's $3.9bn restatement in June 2002 was the extreme. Cisco wrote down $2.25bn of inventory in April 2001 as the dark-fibre and telecom-equipment glut became visible. The NASDAQ fell from 5,048.62 on 10 March 2000 to 1,114.11 on 9 October 2002 — a −77.9% drawdown that erased roughly $5 trillion of market value. European equivalents (Deutsche Telekom, Nokia, Marconi) followed, and Japanese capex exposure (Fujitsu, NEC) showed up two quarters later.`,
    },
    recovery: {
      headline: 'Twelve and a half years to a new high',
      stat: 'Peak reclaimed 23 Apr 2015 · 4,579 days',
      body: `The NASDAQ did not reclaim its March 2000 peak until 23 April 2015 — 4,579 days later, 12.5 years. Measured in constant dollars the index did not regain its peak purchasing power until well into 2016. Sarbanes-Oxley (30 July 2002) criminalised false executive certification and created the PCAOB. The Fed cut funds to 1.00% by June 2003 and held it there for a year — a monetary stance that materially contributed to the housing-boom on-ramp that followed. The surviving winners mattered: Amazon's revenue grew from $1.6bn in 1999 to $7.0bn in 2004; Priceline, Microsoft and a handful of others compounded into the largest companies in the world. The lesson was not "the internet was fake" but "a real inflection and speculative pricing can coexist."`,
    },
  },

  housing: {
    formation: {
      headline: 'Cheap money meets a long-held memory',
      stat: 'Fed funds 1.00% (Jun 2003) · 30-yr mortgage 5.23%',
      body: `The dot-com response rate — 1.00% through most of 2003–2004 — was the starting pistol. Thirty-year fixed-rate mortgages fell to a then-historic low of 5.23%, refinancing surged, and the US had not seen a sustained nominal national home-price decline since the 1930s. That institutional memory was reflected in risk models — "US home prices never fall nationally" was literally an input assumption. Low global rates plus apparently-diversified AAA-labelled structured credit created the appearance of risk-adjusted yield, and foreign demand for dollar-denominated securitised credit (Europe, Asia) supplied the marginal buyer.`,
    },
    expansion: {
      headline: 'Houses became collateral for everything',
      stat: 'Case-Shiller +85% nationally (Jan 2000 – Jul 2006)',
      body: `From January 2000 to July 2006 the Case-Shiller US National Home Price Index rose roughly 85%. "Originate-to-distribute" broke the alignment between who underwrote a loan and who bore its loss. Stated-income and NINJA (no income, no job, no assets) loans brought in borrowers who would not have previously qualified. Private-label MBS issuance peaked above $1.1 trillion in 2005 — almost half the market — while CDOs, synthetic CDOs and credit-default swaps wrote additional insurance on these pools. AIG's Financial Products unit alone had written more than $440bn of notional CDS protection by 2007. The home itself became the asset that underpinned a far larger derivative structure.`,
    },
    warning: {
      headline: 'Delinquencies turned up early',
      stat: 'HSBC +$10.6bn impairment (7 Feb 2007) · BNP suspensions (9 Aug 2007)',
      body: `Mortgage delinquencies began rising in late 2006 — twelve months before equity markets peaked. HSBC booked a $10.6bn impairment at Household International on 7 February 2007. Two Bear Stearns credit hedge funds collapsed in July 2007. BNP Paribas suspended three funds on 9 August 2007, the first observable interbank-funding stress — banks could no longer price the subprime paper on each other's balance sheets. By December 2007 ABX indices on subprime BBB tranches had fallen below 50¢. The credit market was pricing a crisis the equity market would not price for another nine months.`,
    },
    collapse: {
      headline: 'Investment banks had become hedge funds',
      stat: 'Lehman $639bn assets (15 Sep 2008) · AIG $85bn Fed facility',
      body: `Investment-bank leverage ratios climbed to 25–35×. Repo and ABCP funding — short-dated money financing long-dated ABS — was structurally fragile, and Fannie Mae and Freddie Mac insured roughly $5 trillion of mortgages on very thin capital. Bear Stearns required a $29bn Fed-facilitated rescue on 16 March 2008. Fannie/Freddie entered conservatorship on 7 September 2008. Lehman Brothers filed Chapter 11 on 15 September 2008 with $639bn in assets — the largest bankruptcy in US history. AIG received an $85bn Fed facility the next day with 79.9% equity warrants. The Reserve Primary Fund "broke the buck" on 16 September, triggering a money-market-fund panic. Short-term dollar funding stopped working, and the Fed opened swap lines to central banks worldwide.`,
    },
    intervention: {
      headline: 'Trillions of fiscal and monetary response',
      stat: 'TARP $204.9bn disbursed · Fed balance sheet $0.9tn → $2.3tn',
      body: `TARP was authorised on 3 October 2008; its Capital Purchase Program disbursed $204.9bn across 707 institutions. The Fed began QE1 in December 2008, held the funds rate at 0–0.25% through December 2015, and its balance sheet grew from about $900bn to $2.3tn during 2008–2009 alone. The American Recovery and Reinvestment Act (17 February 2009) added $787bn of fiscal stimulus. Dodd-Frank (21 July 2010) created orderly-liquidation authority, the Volcker rule, and the CFPB. These responses stopped the acute phase — but entrenched the zero-rate regime and the enlarged central-bank balance sheet as new structural features of the financial system.`,
    },
    recovery: {
      headline: 'The scars measured in percentage points',
      stat: 'US unemployment 4.6% → 9.6% · real GDP +2.0% → −2.6%',
      body: `US unemployment rose from 4.6% in 2007 to 9.6% in 2010 — a +5.0 pp shock. Real GDP growth went from +2.0% to −2.6% — a swing of −4.6 pp. Roughly 9.3 million US homes were lost to foreclosure or short sale between 2006 and 2014; the homeownership rate fell from 69.0% in 2004 to 63.4% in 2016. Peripheral Europe took the housing-correction channel even harder — Spain's unemployment jumped +9.6 pp between 2007 and 2010, with youth-unemployment above 40% at the trough across Spain, Ireland, Greece and Portugal. Case-Shiller did not recover to its nominal 2006 peak until October 2016. The underlying lesson is that leverage inside the financial system is the mechanism that turns a pricing error into a crisis.`,
    },
  },

  china_property: {
    formation: {
      headline: 'The 2008 stimulus pointed at concrete',
      stat: 'RMB 4tn (~US$586bn) stimulus · BIS credit gap > +20pp',
      body: `After 2008, property became the counter-cyclical lever. Rapid urbanisation and surplus household savings produced genuine structural demand; the RMB 4 trillion (~US$586bn) stimulus of 2008 directed overwhelmingly to infrastructure and public housing turned that demand into a growth engine. Local-government financing vehicles (LGFVs) emerged as a parallel borrowing channel, and offshore USD bond issuance by developers grew rapidly from 2015 to 2020. The BIS credit-to-GDP gap for China's non-financial private sector stayed above +20 pp from 2015 through 2019 — the longest and largest persistent gap in the BIS panel. At peak, real estate and its multipliers accounted for roughly 25% of national GDP.`,
    },
    expansion: {
      headline: 'Presale cash paid for the next launch',
      stat: 'Evergrande peak offshore USD bonds ~$20bn',
      body: `Mortgage rates fell, household leverage was still low by DM standards, and local governments earned 25–40% of fiscal revenue from land sales — creating an administrative incentive to keep prices rising. Developers used presale deposits as revolving project finance: cash from buyers of unbuilt apartments paid for the next launch. Offshore USD bond issuance supplied the next ring of financing — Evergrande alone had roughly US$20bn outstanding at peak. Wealth-management products and shadow-banking channels layered on another tier. The structure worked only while new launches kept pace with completions.`,
    },
    warning: {
      headline: 'Three Red Lines drew the perimeter',
      stat: 'Shadow-banking squeeze 20 Jun 2013 · Three Red Lines 20 Aug 2020',
      body: `The 20 June 2013 shadow-banking squeeze — overnight SHIBOR spiked above 13% intraday as the PBoC refused to backstop wealth-management product funding — was the first serious public signal of fragility. The Shanghai Composite crash of June–August 2015 drew a government response of price-support measures. On 20 August 2020 Beijing announced the "Three Red Lines": liability-to-asset below 70%, net gearing below 100%, cash-to-short-term-debt above 1.0. Most listed developers breached at least one. The policy was the point at which authorities deliberately tightened the sector rather than attempt to re-float it, transforming a leverage problem into a liquidity one.`,
    },
    trigger: {
      headline: 'Evergrande, then Country Garden, then the cascade',
      stat: 'Evergrande winding-up 29 Jan 2024 · liabilities > US$300bn',
      body: `Evergrande announced its inability to pay on 3 December 2021; Fitch cut it to RD on 9 December. Country Garden — previously the largest Chinese developer by sales — defaulted on offshore obligations on 10 October 2023. The Hong Kong High Court ordered Evergrande wound up on 29 January 2024, with reported liabilities above US$300bn. The offshore China high-yield index segment fell more than 70% from its 2020 peak. Commodity-exporter demand (iron ore, copper) weakened — Australian and Brazilian export-price indices rolled over — and Hong Kong property-adjacent banks absorbed significant loan-loss provisions. By 2022 an estimated 20 million unfinished or delayed presale homes drove "mortgage boycott" movements across cities.`,
    },
    current: {
      headline: 'A slow, stratified contraction',
      stat: 'BIS price index: peak ~125 → 113 (2026 Q2) · credit gap now −5pp',
      body: `The BIS China nominal residential price index peaked mid-2021 at roughly 125; by 2026 Q2 it was 112.9, still drifting lower with no sustained recovery. The credit-to-GDP gap has turned negative (−5 pp in 2026 Q1) as credit grew slower than nominal GDP. The developer sector is stratified: state-backed firms (COLI, Vanke) remain stable; selective private survivors (Longfor) are still solvent; defaulted peers (Evergrande, Country Garden, Sunac) are in restructuring or liquidation. Policy response has been incremental — the PBoC cut the 5-year LPR by 15 bps on 20 May 2022, the largest single cut on record, and the coordinated PBoC/NFRA/CSRC package of 24 September 2024 layered RRR cuts, mortgage reductions and a stock-stabilisation facility. Household wealth — home equity is the largest Chinese household asset — has contracted measurably for the first time since reforms began.`,
    },
  },

  ai: {
    formation: {
      headline: 'Deep learning became a step function',
      stat: 'Transformer (2017) · GPT-3 (2020) · ChatGPT (30 Nov 2022)',
      body: `The 2017 Transformer architecture, scaled by 2020's GPT-3 and operationalised by 2022's ChatGPT, delivered a capability step-change visible enough to move hyperscaler capex plans within one annual cycle. The Epoch AI catalogue records 1,102 notable models (1950–2026) with training compute rising roughly 4–5× per year at the frontier for more than a decade — many orders of magnitude of compute into a single cohort of systems. Where the dot-com boom was a story about a new medium, this one is a story about a new input: compute, treated as a drop-in substitute for engineering headcount. That substitution thesis is what every capex number below is ultimately pricing.`,
    },
    expansion: {
      headline: 'NVIDIA reorganised around AI',
      stat: 'NVDA FY23 → FY26 revenue 8.0× · FY26 revenue $215.9bn',
      body: `Microsoft's January 2023 multi-billion-dollar OpenAI partnership anchored competitive responses from Alphabet (DeepMind + Google), Amazon (Anthropic investment plus in-house Trainium), Meta (open-weight Llama) and Oracle. Chip-supply constraint created a "winner-take-most" land-grab mentality. NVIDIA's data-center revenue reorganised the company: FY26 (ending 25 January 2026) revenue reached US$215.9bn, net income US$120.1bn, FCF US$96.7bn — 8.0× FY23 revenue in three years. NVIDIA crossed $1tn in market cap on 30 May 2023 and briefly became the most-valuable listed company on 18 June 2024. The run is wider than one chart: 35% of 2023–2025 S&P 500 return is attributable to a small number of AI-exposed firms.`,
    },
    capex_boom: {
      headline: 'Hyperscaler capex went from stewardship to arms race',
      stat: 'MSFT $115.9bn · AMZN $131.8bn · GOOGL $91.4bn · META $69.7bn (FY25)',
      body: `Approximate 2025 annual capex at the major hyperscalers: Microsoft (FY26, June) $115.9bn; Alphabet (2025) $91.4bn; Amazon (2025) $131.8bn; Meta (2025) $69.7bn; Oracle (FY26, May) $55.7bn. In two years hyperscaler capex-to-revenue roughly doubled — Oracle to 83%, Meta to 35%, Microsoft to 35%. Depreciation on these builds is being recognised on 5–6 year schedules, pulling future expense into the present reported earnings and assuming an asset life that frontier-model turnover may not honour. Stargate — the $500bn joint venture announced 21 January 2025 (OpenAI, SoftBank, Oracle, MGX) — formalised this intensity as a multi-year commitment rather than a response to current demand.`,
    },
    fcf_pressure: {
      headline: 'Free cash flow is being redirected into racks',
      stat: 'AMZN FCF $32.9bn (2024) → $7.7bn (2025) · ORCL FCF −$23.7bn (FY26)',
      body: `Historically, hyperscaler free cash flow was cumulative and large. It is now being partly redirected into AI infrastructure, with visible second-order effects. Amazon's FCF fell from $32.9bn in 2024 to $7.7bn in 2025 despite higher net income — a classic capex-ahead-of-returns signal. Oracle's FY26 FCF is negative $23.7bn. Microsoft's FY26 capex is roughly 35% of revenue; Meta's 2025 capex the same. Private-market equity and vendor-financed relationships are filling some of the gap; purchase-commitment footnote disclosure at AMZN, GOOGL, MSFT and META is rising. The question each financial statement is now implicitly asking is whether AI revenue growth will arrive in time to make this capex IRR-positive on its 5–6 year amortisation.`,
    },
    comparisons: {
      headline: 'What rhymes — and what doesn\'t',
      stat: 'AI boom ~equity-financed · prior booms ~credit-financed',
      body: `Three contrasts matter. First, financing: the dot-com and housing booms both relied heavily on credit; this one is still predominantly equity-financed at the frontier-model layer, so a correction would hit shareholders before it hit depositors or mortgage holders. Second, concentration: NVIDIA's FY25 10-K discloses Customer A at 12% of revenue with multiple indirect customers above 10% — a pattern analogous to AIG's counterparty concentration before 2008. Third, circularity: OpenAI → Microsoft Azure → NVIDIA GPUs → TSMC fabs forms a revenue chain whose pass-throughs create optical growth but consume cash at each step, structurally similar to China property's presale financing. These are the three analogues to watch — not because they predict a collapse, but because they are the pressure points where prior booms broke.`,
    },
    current: {
      headline: 'What we do not know yet',
      stat: 'Open questions on compute payback, concentration and policy',
      body: `Four open questions sit under current prices. Does the ~$200–400bn of annual hyperscaler AI capex earn an acceptable return within its depreciation schedule? Does frontier-model performance saturate below the price users are willing to pay? Does a competitive disruption — DeepSeek-style, robotics, on-device models — materially change the capex-return calculus (DeepSeek-R1 on 20 January 2025 took > $500bn off US AI-exposed market cap in one day)? Does the private layer (OpenAI, Anthropic, xAI) consolidate or fragment? US export controls (Oct 2023 expansion), the EU AI Act (13 Mar 2024) and rising scrutiny of customer-concentration disclosures are the policy backdrop. This chapter does not conclude a bubble — it presents the evidence required to tell one.`,
    },
  },
}

export function storyFor(chapterId, sectionId) {
  return SECTION_STORIES[chapterId]?.[sectionId] ?? null
}
