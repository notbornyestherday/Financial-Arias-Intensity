# Related-work search log

Goal: find any prior use of Arias intensity, the Husid curve or significant duration on financial data, so the paper positions FAI correctly. A search cannot prove that nobody has done this; the log records how thoroughly it was checked. The paper makes no claim to be first ("adapts a measure from earthquake engineering").

Protocol (written before searching, Notion task of 2026-11-17):
1. Citation chasing in Google Scholar: papers citing Arias (1970), Husid (1969) and Trifunac & Brady (1975), searched within for finance terms.
2. Direct terms in SSRN, RePEc/IDEAS, arXiv q-fin and Google Scholar.
3. Finance's own names for the same objects (intraday concentration, Herfindahl of realized variance, volatility and drift bursts, intraday periodicity, realized quarticity).
4. Seismology lineages in finance (Omori law, Hawkes/ETAS, Gutenberg-Richter).
5. Screening: title and abstract; any paper that applies Arias intensity, Husid curves or significant duration to financial data is read in full.

## Step 1: Google Scholar citation chasing (2026-11-19, 19:20-19:35 PT)

Run by Claude in the Claude desktop app's built-in browser, with Esther present. No CAPTCHA was hit.

| # | Search | Results | Screened | Relevant |
|---|---|---|---|---|
| 1 | Within the 3,195 papers citing Arias (1970): `stock OR financial OR finance OR "asset prices"` | ~696 | first 20 | 0 (all engineering: "financial losses", "building stock") |
| 2 | Within Arias (1970) citers: `"stock market" OR "financial market" OR "financial markets" OR "stock returns" OR "realized volatility" OR "realized variance"` | 4 | 4 | 0 |
| 3 | Within Arias (1970) citers: `volatility OR VIX OR econophysics OR "high-frequency trading" OR "price returns" OR "trading day"` | 5 | 5 | 0 |
| 4 | Within the 2,290 papers citing Trifunac & Brady (1975): `"stock market" OR "financial market" OR "financial markets" OR "stock returns" OR volatility OR VIX OR econophysics OR "realized variance"` | 8 | 8 | 0 |
| 5 | Within the papers citing Husid (1969), two Scholar records (248 + 32 citing): same terms plus `finance` | 3 | 3 | 0 |
| 6 | All of Scholar: `"Arias intensity"` AND (`"stock market"` OR `"financial market(s)"` OR `"stock returns"` OR `"market volatility"`) | 30 | 30 | 0 |
| 7 | All of Scholar: (`"Husid curve"` OR `"Husid plot"` OR `"Husid diagram"`) AND (`stock` OR `volatility` OR `financial` OR `intraday`) | ~115 | first 20 | 0 (all engineering; "stock" = building stock) |

Notes:
- The finance-looking hits in 2, 3 and 6 are academia.edu pages whose indexed text mixes unrelated documents (for example an engineering paper whose snippet mentions an Indian stock-market GARCH study), or engineering papers that mention stock-market forecasting in passing as a use of neural networks. None applies Arias intensity, the Husid curve or significant duration to market data.
- Search 1 is too broad ("financial losses", "building stock"); searches 2 and 3 are its refinement.

Result of step 1: no paper found that applies Arias intensity, the Husid curve or significant duration to financial data.

Limits of step 1: "search within citing articles" depends on Scholar's full-text index and misses papers that do not cite these three works; broad searches were screened on their first 20 results only; working papers outside Scholar's index are covered by step 2 (SSRN, RePEc/IDEAS, arXiv q-fin), still to run.

## Step 2: direct terms in arXiv, RePEc/IDEAS and SSRN (2026-11-19, 19:25-19:45 PT)

Same browser, same session.

| # | Source and search | Results | Screened | Relevant |
|---|---|---|---|---|
| 8 | arXiv, all fields: `"Arias intensity"` | 4 | 4 | 0 (all physics.geo-ph or stat.AP, ground motion) |
| 9 | arXiv, all fields: `Husid` | 1 | 1 | 0 (physics.geo-ph) |
| 10 | arXiv, all fields: `"significant duration"` | 7 | 7 | 0 (none in finance) |
| 11 | RePEc/IDEAS, whole record: `"Arias intensity"` | 16 | 16 | 0 (Natural Hazards and engineering journals indexed in RePEc) |
| 12 | RePEc/IDEAS: `Husid` | 1 | 1 | 0 (an author named Hušidić) |
| 13 | RePEc/IDEAS: `("significant duration" \| "strong-motion duration" \| "earthquake engineering") + (volatility \| "stock market" \| returns)` | 7 | 7 | 0 |
| 14 | SSRN, Boolean, title + abstract + keywords + full text: `"Arias intensity" AND (stock OR volatility OR financial OR market)` | 73 | 73 | 0 (all engineering and geoscience preprints) |
| 14a | SSRN, same fields: `Husid AND (stock OR volatility OR returns OR financial)` | 8 | 8 | 0 (engineering; two law papers matching other words) |
| 14b | SSRN, same fields: `("significant duration" OR "strong-motion duration" OR "earthquake engineering" OR seismology) AND ("realized variance" OR "realized volatility" OR intraday)` | 36 | all on one page | 0 applications; lineage neighbours: a Richter-scale analogue for the size of financial crises ("The Financial Crises Magnitude: An Approach Based on the Earthquake Richter Scale"), Petersen et al. on Omori laws (also on arXiv), Hawkes-process papers including a classification of flash crashes with a Hawkes(p,q) model |

SSRN's bot check blocked the desktop app's built-in browser, so the SSRN searches (14-14b) ran in Esther's own Chrome through Claude in Chrome, where no check appeared (19:35-19:45 PT). A first web-search fallback (`site:papers.ssrn.com "Arias intensity"`) returned no SSRN pages and is superseded by 14-14b. SSRN's full-text field covers posted PDFs.

arXiv's "all fields" search covers titles, abstracts and metadata, not full text. IDEAS searches bibliographic records, not texts.

## Step 3: finance's own names for the same objects

Purpose: the nearest neighbours for the related-work section, not novelty.

| # | Search (Google Scholar) | Results | Screened | Neighbours worth citing |
|---|---|---|---|---|
| 15 | `intraday ("volatility concentration" OR "concentration of volatility" OR "volatility bursts" OR "timing of volatility") realized` | ~260 | first 10 | Ferriani and Zoi (2022), price-jump dynamics in Europe and the US; Sun, Rezania, Rachev and Fabozzi (2011), intraday effects of economic releases |
| 16 | `"drift burst" OR "volatility burst" intraday high-frequency` | ~100 | first 10 | Christensen, Oomen and Renò (Drift Burst Hypothesis; SSRN 2842535); Bates (2019, Journal of Finance), how crashes develop through intradaily volatility; Jagannathan, Pelizzon, Schaumburg et al. (2022, JFE), recovery from fast crashes; Liao, Evans and Gilder (2022), forecasting volatility with drift-burst information; Bajgrowicz, Scaillet and Treccani (2016), spurious jump detections and news; Kolokolov (2026), drift bursts in pure jumps |

Most relevant for positioning: Bates (2019) (how intraday volatility evolves through crashes, close to H1a), Jagannathan et al. (2022) (reversal after fast crashes, close to H1b) and Liao, Evans and Gilder (2022) (burst information in volatility forecasts, close to H2). To read before the Results and Discussion drafts.

## Step 4: seismology lineages in finance (arXiv q-fin)

| # | Search (arXiv advanced, q-fin incl. cross-lists, all fields) | Results | Relevant to FAI's question |
|---|---|---|---|
| 17 | `earthquake` | 26 | Lineage, not prior use: Omori, productivity and Båth laws around financial shocks (Petersen, Wang, Havlin and Stanley, PRE 2010; arXiv 1006.1882); market dynamics before and after interest-rate changes (Petersen et al., PRE 2010; arXiv 0903.0010), close to H1c's FOMC days; earthquake inter-event-time theory applied to markets (arXiv 1610.08921); Hawkes processes (arXiv 1507.02822, 1401.0903); the rest are catastrophe insurance and risk |
| 18 | `seismic OR seismology OR seismological OR Gutenberg-Richter` | 11 | Aftershocks of crashes (1987, 2008, COVID-19; arXiv 2012.03012); relaxation after volatility shocks (arXiv 0709.1219); a wavelet method for classes of price jumps (arXiv 2404.16467); nonlinear Hawkes power laws |
| 19 | `Omori` | 14 | Lillo and Mantegna (cond-mat/0111257); Weber et al. (physics/0611093); Petersen et al. (above); aftershocks after the RUB/USD crash (1706.03246) |

None of the lineage papers uses Arias intensity, the Husid curve or significant duration; they borrow event-count laws (Omori, Gutenberg-Richter, Båth) and self-exciting point processes (Hawkes/ETAS), not energy-timing measures.

## Summary

Across 22 searches in Google Scholar, arXiv, RePEc/IDEAS and SSRN (full text), run on 2026-11-19, no paper was found that applies Arias intensity, the Husid curve or significant duration to financial data. The closest finance work studies the same phenomenon with other tools: drift bursts, jumps, crash dynamics, Omori-type relaxation and Hawkes processes. The seismology borrowings in finance are event-count laws (Omori, Gutenberg-Richter, Båth), magnitude scales and self-exciting point processes, not energy-timing measures.

What the paper may say: "As far as a documented search of Google Scholar, arXiv, RePEc and SSRN found (paper/related_work_search.md), Arias intensity and Husid-curve durations have not been applied to market data before." Not "first".

Limits: Scholar's "search within citing articles" misses papers that do not cite Arias (1970), Husid (1969) or Trifunac and Brady (1975); arXiv and IDEAS search metadata and abstracts, not full text; broad Scholar queries were screened on their first 10-20 results; journals indexed in none of these four sources (for example some physics journals) were not searched separately. To recheck before v1.0 (January 2027).
