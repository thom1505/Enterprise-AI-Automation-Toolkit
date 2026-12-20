# Migration, youth opportunity and inclusive development in CARICOM

**Bridgewell R16 research note — exploratory aggregate analysis, 19 December 2026.** Not submitted, peer reviewed, or accepted.

[Illustrated research note](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r16/research-report.html) · [Interactive country evidence](https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/r16/)

## Abstract
This release expands the R15 gender and race-relations observatory to examine additional socioeconomic inclusion dimensions across 15 CARICOM members. It integrates six common-year international indicators with selected historical national evidence on gender-based violence, child functioning, social transfers, national labour force participation and Venezuelan migrants' reported documentation in Trinidad and Tobago. There are 68 observed regional cells of 90 planned and 65 national observations across six members. Eight of ten matched female/male 2025 modelled youth NEET rates are higher for females; the unweighted median paired difference is 6.35 percentage points. International migrant stock sums to 501,431 across 14 available members in the 2024 display vintage. These findings identify evidence needs and policy questions, not programme impact, discrimination causation or intersectional effects.

## 1. Scope and questions
- How much variation is there in migrant stock and youth opportunity, and which members have missing evidence?
- What do matched female/male NEET estimates show, and where are findings sensitive to country selection?
- What do historical national surveys reveal about violence, social benefit receipt, functional difficulties and local labour participation?
- Which national institutional records require validation before proposing a rights-based intervention?

Scope: 15 CARICOM full members, including Montserrat; associates excluded. [CARICOM membership](https://caricom.org/member-states-and-associate-members/). Every member retained even where unavailable.

## 2. Data and methods
World Bank WDI displayed UN DESA 2024 migrant stock counts and percentages using SM.POP.TOTL and SM.POP.TOTL.ZS; migrant estimates generally reflect birthplace, or foreign citizenship if unavailable, at midyear. Neither counts nor percentages measure recent inflows, migrant status, service access or social acceptance. WDI/ILOSTAT 2025 modeled youth NEET total, female, male and youth unemployment: SL.UEM.NEET.ME.ZS, SL.UEM.NEET.FE.ME.ZS, SL.UEM.NEET.MA.ME.ZS, SL.UEM.1524.ZS (ILO source access date shown January 17, 2026). NEET denominator is youth age 15–24; unemployment denominator is the youth labour force. These are not interchangeable. No re-estimation from displayed totals. Modelled values can contain nationally reported and imputed estimates; exact raw API vintage is not archived in R16.

Pinned source transcriptions include reference periods, source locators and denominators. Regional medians are unweighted available-member summaries, not CARICOM population estimates. Gap = female minus male NEET in percentage points. LOO median sensitivity is calculated removing one available country at a time, not a confidence interval. Regional stock sum excludes unavailable Montserrat. No joint comparison of 2024 migration and 2025 youth estimates, no derived prevalence, prediction model or composite index.

National observations retain distinct categories and evidence instruments. Jamaica MICS 2022 uses reported weighted counts and separate marginal groups; outcomes by household-head ethnicity do not classify child ethnicity. Belize LFS age groups (14–24/25+) differ from ILO age bands and October 2022 differs from September field rounds. UN Women comparative brief p12 and p16 supplies country survey years and historical IPV estimates in ever-partnered women ages 15–64. Lifetime and prior-12-month measures differ; use physical/sexual in both periods, not all forms for the current measure. IOM DTM snowball sampling in 2023 is non-probability; respondent shares cannot represent the migrant population. No face-level identifying data.

## 3. Results

### Migration and opportunity
| Metric | Reference | Observed / 15 | Median (available members) | Range |
|---|---|---:|---:|---:|
| Migrant stock share | 2024 | 14 | 7.85% | 0.2–32.5% |
| Youth NEET total | 2025 | 10 | 22.1% | 14.9–43.0% |
| Youth unemployment | 2025 | 10 | 19.8% | 8.2–41.9% |
| Paired female minus male NEET | 2025 | 10 | +6.35 pp | −7.9 to +21.4 pp |

NEET female rates exceed male rates in 8/10 matched members; Barbados and Saint Lucia show the reverse. The paired median LOO range is 5.9–6.8 pp. This is a descriptive stability check only, including modelled inputs. TTO NEET 17.7% female/12.2% male (gap 5.5 pp); Belize difference 21.4 pp. No cross-sectional associations are interpreted as causal.

### National gender-based violence evidence
| Member (survey field year from comparative brief) | Lifetime any IPV, four forms (%) | Lifetime physical/sexual IPV (%) | Prior 12 months physical/sexual IPV (%) |
|---|---:|---:|---:|
| Grenada (2018) | 39 | 29 | 6 |
| Guyana (2018) | 55 | 38 | 11 |
| Jamaica (2016) | 39 | 28 | 7 |
| Suriname (2018) | 48 | 32 | 6 |
| Trinidad and Tobago (2017) | 44 | 30 | 6 |

Ever-partnered women 15–64. Historical rounded estimates from UN Women comparative brief; no current-condition inference or significance test. Separate country service referrals and secure survivor-centred monitoring recommended. The range is not a ranking of countries on safety. Current IPV is not the complement of lifetime IPV.

### Social protection and disability inclusion
Jamaica MICS 2022, ages 2–17 combined child functioning: 6.4% overall; 8.8% poorest and 4.1% richest wealth quintile (4.7 pp), 7.5% male and 5.3% female (2.2 pp). These are caregiver reports, not clinical diagnoses. Black household-head/Other rates are separate marginals, not individual ethnic classification; they do not show a gender-by-ethnicity effect. Age-specific subcolumns were not acquired due to apparent inconsistency in indexed tables; combined headline was checked against MICS summary and combined sex/wealth cells.
 
69.9% of household members are in households receiving a social transfer or benefit in the preceding three months. Within the bottom two wealth quintiles, 56.2% of households report such receipt; 69.8% female-headed versus 42.0% male-headed (27.8 pp). Thus 43.8% of bottom-two-quintile households reported no benefit within the recall period, not necessarily eligible but excluded. Member and household denominators are different; relative asset wealth is not income poverty. Receipt does not measure adequacy or causal effectiveness.

### National labour and migration evidence
Belize September 2024 LFS: 55.9% male / 31.6% female youth ages 14–24 participate in labour force (24.3 pp); ages 25+ 75.2% and 47.5% (27.7 pp). Five survey rounds provide descriptive historical series only with an October 2022 field period. Trinidad and Tobago 2023 IOM DTM: 1,395 Venezuelan national respondents analyzed (from 1,417 total migrants interviewed); around 71% of respondents report not holding evidence of educational background. Selection bias and unknown item-level n prevent population extrapolation; use as a service-design question concerning documentation and qualification recognition, not general immigrant prevalence.

## 4. Operational implications
The programme is able to deliver a reproducible evidence baseline, source inventory, structured data files, integrated dashboard, stakeholder consultation worklist and intervention monitoring design. Proposed policy questions: school-to-work pathways, inclusive market access, disability-accessible services, low-income households' benefit information and navigation, migrant qualification recognition, and safe survivor referral. Validate with representative data and affected communities; do not target individuals based on race, disability or assumed legal status. The architecture can support SDG 5, 8, 10, 16 and social protection assessment, but selected MICS indicators are not interchangeable with ILO SDG 1.3.1 effective cash-benefit coverage.

## 5. Research limitations and publication requirements
- Source transcriptions are single-analyst and aggregate; not independently verified against downloaded originals; no complex survey weights, strata, clusters, standard errors or causal identification.
- Same-year WDI groups are separated; missing countries retained, no imputation by Bridgewell. Model inputs may embed provider imputation. Different country surveys, survey periods, and indicators not pooled.
- MICS and national survey cross-tabulated outcomes require authorized release or restricted-access analysis. Marginal sex/ethnicity figures cannot be multiplied to manufacture intersectional estimates.
- Need broader disability, social protection, recent household living conditions and migrant service-access observations; comparable ILO social protection Annex 5.2 is a future acquisition source, not acquired data.
- No legal, programme effect or field-validation claim. No human review or conference acceptance claimed.

## References and reproducibility
- [R15 research and sources](../R15/REPORT.md)
- [WDI migrant count](https://data.worldbank.org/indicator/SM.POP.TOTL?locations=ZJ-GY), [migrant share](https://data.worldbank.org/indicator/SM.POP.TOTL.ZS?locations=ZJ), [UN migrant stock methodology](https://data.un.org/legacy/en/more/technicalnotes.html)
- [WDI NEET total](https://data.worldbank.org/indicator/SL.UEM.NEET.ME.ZS?locations=ZJ), [female](https://data.worldbank.org/indicator/SL.UEM.NEET.FE.ME.ZS?locations=CH-ZJ), [male](https://data.worldbank.org/indicator/SL.UEM.NEET.MA.ME.ZS?locations=ZJ), [youth unemployment](https://data.worldbank.org/indicator/SL.UEM.1524.ZS?locations=ZJ-AG), [ILOSTAT definitions](https://ilostat.ilo.org/methods/concepts-and-definitions/description-labour-force-statistics/)
- [UN Women comparative IPV brief](https://caribbean.unwomen.org/sites/default/files/2022-02/20201009%20CARICOM%20Research%20Brief%205.pdf#page=16)
- [Jamaica MICS EQ.1.4](https://www.unicef.org/jamaica/media/5091/file/Jamaica%20MICS%202022%20Survey%20Findings%20Report%20Part%202.pdf#page=21), [EQ.2.5](https://www.unicef.org/jamaica/media/5091/file/Jamaica%20MICS%202022%20Survey%20Findings%20Report%20Part%202.pdf#page=30), [EQ.2.6](https://www.unicef.org/jamaica/media/5091/file/Jamaica%20MICS%202022%20Survey%20Findings%20Report%20Part%202.pdf#page=32), [headline table](https://www.unicef.org/jamaica/media/5086/file/Jamaica%20MICS%202022%20Survey%20Findings%20Report%20Part%201.pdf#page=38)
- [SIB LFS September 2024](https://sib.org.bz/wp-content/uploads/LabourForce_2024-09.pdf#page=1), [five-round participation chart](https://sib.org.bz/wp-content/uploads/20241211_LFS_202409.pdf#page=6)
- [IOM DTM TTO survey, 2023](https://dtm.iom.int/sites/g/files/tmzbdl1461/files/reports/Final%20Trinidad-and-Tobago-Monitoring-Venezuelan-November-December-2023.pdf)
- [ILO social protection data methodology](https://webapps.ilo.org/static/english/reports/flagship/world_social_protection_report_2024-26/Annex.html) (future source).
- [Source register](data/sources.json) and [reproducible calculations](README.md).
