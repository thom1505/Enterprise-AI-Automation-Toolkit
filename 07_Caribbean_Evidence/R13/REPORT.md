# R13 | Building a source-grounded Caribbean country diagnostic

*Technical working note — 19 December 2026. Exploratory, not peer reviewed.*

## Purpose
Bridgewell is developing a common evidence base for country diagnostics, proposal design, digital inclusion, water infrastructure, climate vulnerability and programme monitoring. R13 separates source discovery from actual numerical evidence, maps 42 document families onto 12 diagnostic dimensions, and keeps the full 15-member CARICOM scope, including Montserrat, visible even when data are missing.

## Initial evidence acquisition
| Measure | Result |
|---|---:|
| National members in registry | 15 |
| Source records (official publication pages, portals, announcements, catalogues and an archive) | 76 |
| Specific report / published-result links, including regional and alternative editions | 28 |
| Document-family worklist slots | 630 |
| Country-document slots with a specific publication or results link | 20 |
| Discovery-only slots | 14 |
| Not yet located | 596 |
| Transcribed report observations | 27 (4 countries) |
| CARICOM census snapshot rows | 10 (7 screening-only; 3 review-required) |
| Archived WDI internet-use records | 350 (343 non-null, 7 null) |

The 630-slot grid is a collection checklist, not a requirement that every country produce every publication, nor an index of 630 acquired documents. The inventory is versioned by date but does not assert the latest edition for each source. The first release includes national statistical entry points for all members, Caribbean agency portals, specific reports and donor strategies. Source access/period and official links are in the registry; report files themselves were not archived.

## Selected results and implications
| Country / period | Evidence-derived diagnostic | Result | Original publication |
|---|---|---:|---|
| Trinidad and Tobago 2022 | Basic vs safely managed drinking water service, published rates | 99.4% vs 58.2% (41.2 pp gap) | [CSO/UNICEF MICS, printed p.37 / PDF p.53](https://www.unicef.org/easterncaribbean/media/4076/file/Findings%20of%20MICS%20%282024%29.pdf#page=53) |
| Trinidad and Tobago 2022 | Basic service vs source available when needed | 99.4% vs 70.0% (29.4 pp difference) | Same MICS indicator table (different definitions) |
| Belize 2022 | Rural vs urban multidimensional poverty incidence | 37.4% vs 11.8% (25.6 pp gap) | [SIB 2022 census MPI report, PDF p.24](https://sib.org.bz/wp-content/uploads/MultidimensionalPovertyIndexReport_2022.pdf#page=24) |
| Saint Lucia 2006–2016 | National money-metric poverty headcount | 28.8% to 25.0% (-3.8 pp) | [National Report of Living Conditions 2016, PDF p.19](https://www.stats.gov.lc/wp-content/uploads/2019/01/Saint-Lucia-National-Report-of-Living-Conditions-2016-Final_December-2018.pdf#page=19) |
| Guyana 2012–2022 | Census population change | +131,719 persons | [Bureau of Statistics, preliminary census results](https://statisticsguyana.gov.gy/census/) |

The MICS service definition gap indicates an investigation priority in availability and quality, not direct proof of household-level overlap or quantified intervention impact. The Belize and Saint Lucia poverty measures are **not comparable** across countries: different concepts and dates. Guyana's preliminary population results and coastal/hinterland and household statistics motivate geographic planning; they do not establish demand, engineering design loads or forecast migration. The resident foreign-born share has its own denominator and possible undercount noted by the national source.

### Internet use
Reusing the existing full-precision R7c WDI/ITU archive (lastupdated field 2026-12-16), 13 of 14 sovereign members have 2024 values (Suriname missing; Montserrat outside the archive). The observed-country mean is 76.32%, median 76.88%, and range 47.86–92.47%. These are unweighted descriptive country statistics, distinct from the R4a rounded display analysis. The 350 country-year records span 2000–2024; no assumption of independent observations or causal changes. [Original indicator and attribution](https://data.worldbank.org/indicator/IT.NET.USER.ZS).

### Census quality control
Two official CARICOM views ([A](https://statistics.caricom.org/?page_id=5545), [B](https://statistics.caricom.org/?p=2151)) disagree on Bahamas census year (2022 / 2021), Montserrat population (4,396 / 4,386) and median age (41.5 / 43.5). The St. Kitts and Nevis national census report (PDF p.13) identifies a 2022 count where view A labels 2021. The Bahamas national report (PDF p.8) identifies 2022. Four discrepancies are preserved and three countries held across derived census screening measures; a verified primary-source reconciliation is a review task. The source views do not constitute independent empirical replication. Missing fields remain null. Dwelling units per 1,000 population are a descriptive ratio, not occupancy, housing adequacy or a same-year regional ranking.

## Relevance to core services
- **Digital inclusion:** combine compatible ICT measures with survey-based affordability, accessibility and household inequalities after obtaining the appropriate data.
- **Infrastructure and climate:** use WASH service quality, census geography and climate strategy evidence to scope assessments; validate with measured infrastructure and risk data.
- **Innovation and development:** match evidence gaps and intervention needs to national plans, CDB/IDB/World Bank strategies and UN cooperation documents. Do not assume financing commitment.
- **AI knowledge system:** source-grounded keyword retrieval over the curated evidence and original links. Full-text ingestion, approved-use licensing, independently labelled retrieval benchmarking and generated-answer verification remain future work.

## Research extensions
1. Progressively acquire country reports, check provenance and rights, and reconcile discrepancies with national statistical offices.
2. Execute the 22-series public WDI acquisition separately on an internet-connected machine with response receipts. Extend ECLAC, ILOSTAT, UN SDG, ITU and national dataset adapters after validating their metadata and terms.
3. Extract standardized national and subnational indicators, survey weights/uncertainty where authorized, and comparable definitions; retain explicit missingness. Do not invent data to complete the matrix.
4. Preregister comparison and harmonization rules; request an independent source/data review and a real-client acceptance pilot before publication claims.

## Limitations
Source pages were inspected via web retrieval and selected aggregate facts transcribed. No full report files or microdata were downloaded, no fresh multi-indicator API run completed, and no independent reviewer verified the transcriptions, analytic suitability or policy recommendations. The work is an initial applied research infrastructure and descriptive analysis, not a validated comprehensive country index.
