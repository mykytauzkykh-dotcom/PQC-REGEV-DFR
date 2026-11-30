# SOURCE VERIFICATION — Phase 1

Verification carried out on 2026-11-29 by an AI assistant (Claude) using web search and page fetches.
**The author has not yet checked these sources independently.** A source counts as verified only at the level stated below.

## Levels

| Level | Meaning | Count |
|---|---|---|
| **V2** | Title, authors, venue **and DOI** were seen in a publisher, index (dblp, Crossref, MaRDI, Scilit) or repository record during the session | 34 |
| **V1** | Title, authors and venue (or ePrint number) were seen; the DOI was **not** confirmed, so the DOI field is left empty | 15 |
| **V1p** | Like V1, but the author list was seen only partially. **Must be completed before citing.** | 2 |

Rules applied:
- No DOI was written from memory. Where a DOI was not seen in a record, the field is empty.
- Sources found only in memory and not confirmed in the session were **dropped** (Peng 2011 on reproducibility; Rubino & Tuffin on rare-event simulation; Peikert 2009 STOC; the Saber specification).
- "Seen" means the bibliographic record was seen. In most cases the abstract, **not the full text**, was read. Statements about each paper's results (in `LITERATURE_MATRIX.csv`) paraphrase the abstract or landing page only.

## Items needing the author's attention

| Key | Issue | Action |
|---|---|---|
| `SLZ2024` | Author list incomplete ("and others") | Open ePrint 2024/1979 and copy the full list |
| `CK2026` | Only two authors confirmed (Chen, Kadlec) | Open the IOPscience page and copy the full list |
| `BLPRS2013` | DOI 10.1145/2488608.2488680 was reached, but its title was not visible | Confirm on dl.acm.org, then add the DOI |
| `MR2007` | DOI seen only on an aggregator; volume/pages not confirmed | Confirm on epubs.siam.org |
| `Banaszczyk1993` | Page range differs between records (625–635 vs 625–636) | Check on Springer |
| `KyberSecEst` | Known only from the IETF draft reference; the repository was not opened | Locate the repository and pin a commit hash before use |
| `Cam2026` | The abstract does not state the estimation method | Read the PDF |
| `FLZ2026` | Only the first page was seen | Confirm the full title and contents |
| All V1 items | DOI empty | Optional: add DOIs after checking them on the publisher site |
| Recent 2026 ePrints | Preprints may change | Record the ePrint version date when citing |

## Coverage of the researchers named in the brief

| Researcher | Sources included |
|---|---|
| Oded Regev | Regev2009, Regev2010survey, LPR2010, MR2007, BLPRS2013 |
| Vinod Vaikuntanathan | GPV2008, PVW2008, BGV2012 |
| Chris Peikert | LPR2010, GPV2008, PVW2008, LP2011, Peikert2016, BLPRS2013 |
| Vadim Lyubashevsky | LPR2010, Kyber2018, Kyber2021spec, LS2019 |
| Daniele Micciancio | MR2007, MW2017 |
| Damien Stehlé | LS2015, BLPRS2013, BLLSSS2018, Kyber2018, Kyber2021spec |
| Léo Ducas | ADPS2016, Frodo2016, Kyber2018, Kyber2021spec |
| Peter Schwabe | ADPS2016, Kyber2018, Kyber2021spec, BKLSS2025 |
| Joppe Bos | Frodo2016, Kyber2018, Kyber2021spec |
| Eike Kiltz | HHK2017, Kyber2018, Kyber2021spec |

Including a researcher's work only means it is relevant. It does not imply any contact with, or endorsement by, that researcher.

## Full table

| # | Key | Year | DOI | Level | Seen in |
|---|---|---|---|---|---|
| 1 | `Regev2009` | 2009 | 10.1145/1568318.1568324 | V2 | ACM reference in author PDF; dblp |
| 2 | `Regev2010survey` | 2010 | — | V1 | dblp; researchr; author PDF |
| 3 | `LPR2010` | 2010 | — | V1 | IACR archive PDF; ePrint 2012/230; dblp (both versions) |
| 4 | `LS2015` | 2015 | 10.1007/s10623-014-9938-4 | V2 | MaRDI portal; dblp; ePrint 2012/090 |
| 5 | `BLPRS2013` | 2013 | — | V1 | dblp; arXiv 1306.0281 |
| 6 | `BGV2012` | 2012 | — | V1 | IBM Research page; ePrint 2011/277; ECCC |
| 7 | `GPV2008` | 2008 | 10.1145/1374376.1374407 | V2 | Crossref; researchr; ePrint 2007/432 |
| 8 | `MR2007` | 2007 | 10.1137/S0097539705447360 | V2 | aggregator record (bohrium) + secondary citations (arXiv 1412.7979) |
| 9 | `Banaszczyk1993` | 1993 | 10.1007/BF01445125 | V2 | EuDML; Scilit (DOI) |
| 10 | `Peikert2016` | 2016 | 10.1561/0400000074 | V2 | now publishers page; ePrint 2015/939 |
| 11 | `PVW2008` | 2008 | 10.1007/978-3-540-85174-5_31 | V2 | SRI citation page; dblp; IACR bibtex |
| 12 | `LP2011` | 2011 | 10.1007/978-3-642-19074-2_21 | V2 | Altmetric (DOI); ePrint 2010/613; researchr |
| 13 | `APS2015` | 2015 | 10.1515/jmc-2015-0016 | V2 | DOAJ; MaRDI; dblp |
| 14 | `BLLSSS2018` | 2018 | 10.1007/s00145-017-9265-9 | V2 | Springer PDF (DOI); dblp; ePrint 2015/483 |
| 15 | `MW2017` | 2017 | 10.1007/978-3-319-63715-0_16 | V2 | Springer link; dblp; ePrint 2017/259 |
| 16 | `ADPS2016` | 2016 | — | V1 | USENIX page; ePrint 2015/1092; Ege repository |
| 17 | `Frodo2016` | 2016 | 10.1145/2976749.2978425 | V2 | Google Research page; academia.edu (DOI); ePrint 2016/659 |
| 18 | `Kyber2018` | 2018 | 10.1109/EuroSP.2018.00032 | V2 | CWI repository (DOI); ePrint 2017/634 |
| 19 | `Kyber2021spec` | 2021 | — | V1 | pq-crystals.org PDF |
| 20 | `FIPS203` | 2024 | 10.6028/NIST.FIPS.203 | V2 | csrc.nist.gov; nvlpubs PDF; NIST bibtex |
| 21 | `HHK2017` | 2017 | 10.1007/978-3-319-70500-2_12 | V2 | MaRDI (DOI); ePrint 2017/604 |
| 22 | `DGJNVV2019` | 2019 | 10.1007/978-3-030-17259-6_19 | V2 | Lund University record; dblp; imec repository (DOI) |
| 23 | `DVV2019` | 2019 | 10.1007/978-3-030-25510-7_6 | V2 | ePrint; dblp; imec repository (DOI) |
| 24 | `DRV2020` | 2020 | 10.1007/978-3-030-45727-3_1 | V2 | Crossref; imec repository; ePrint 2019/1399 |
| 25 | `BS2020` | 2020 | 10.1007/978-3-030-44223-1_12 | V2 | Crossref; researchr bibtex; ePrint |
| 26 | `FWZ2022` | 2022 | 10.1007/978-3-031-15777-6_9 | V2 | doi.org landing page; dblp; AMiner (ICICS) |
| 27 | `BGPT2019` | 2019 | — | V1 | ePrint page |
| 28 | `SLZ2024` | 2024 | — | V1p | ePrint page and PDF |
| 29 | `WWJ2024` | 2024 | 10.1049/2024/2786399 | V2 | DOAJ record; Wiley/DOAJ mirrors |
| 30 | `BKLSS2025` | 2025 | 10.1145/3719027.3765218 | V2 | Crossref (DOI); ePrint 2025/1562 |
| 31 | `MS2025` | 2025 | — | V1 | ePrint page; SAC 2026 pre-proceedings PDF |
| 32 | `CK2026` | 2026 | 10.1088/2632-2153/ae3f75 | V1p | IOPscience page; Georgia Southern repository (DOI) |
| 33 | `Cam2026` | 2026 | — | V1 | ePrint page |
| 34 | `Zhou2026` | 2026 | — | V1 | ePrint page |
| 35 | `Xiao2026` | 2026 | — | V1 | ePrint page and PDF |
| 36 | `FLZ2026` | 2026 | — | V1 | ePrint PDF first page |
| 37 | `KyberSecEst` | 2023 | — | V1 | IETF draft text |
| 38 | `CT1965` | 1965 | 10.1090/S0025-5718-1965-0178586-1 | V2 | AMS page |
| 39 | `Pollard1971` | 1971 | 10.1090/S0025-5718-1971-0301966-0 | V2 | AMS page; Scilit (JSTOR DOI 10.2307/2004932) |
| 40 | `LN2016` | 2016 | 10.1007/978-3-319-48965-0_8 | V2 | library record (DOI); ePrint |
| 41 | `Seiler2018` | 2018 | — | V1 | ePrint page |
| 42 | `LS2019` | 2019 | 10.13154/tches.v2019.i3.180-201 | V2 | TCHES landing page (DOI); ePrint |
| 43 | `CP1934` | 1934 | 10.1093/biomet/26.4.404 | V2 | OUP DOI via aggregator; Scilit (JSTOR DOI 10.2307/2331986) |
| 44 | `Wilson1927` | 1927 | 10.1080/01621459.1927.10502953 | V2 | MaRDI (DOI); JSTOR reprint |
| 45 | `BCD2001` | 2001 | 10.1214/ss/1009213286 | V2 | doi.org; Project Euclid |
| 46 | `HLH1983` | 1983 | 10.1001/jama.1983.03330370053031 | V2 | Scilit; PMC reference list |
| 47 | `Hoeffding1963` | 1963 | 10.1080/01621459.1963.10500830 | V2 | MathWorld reference; bibbase (JSTOR DOI 10.2307/2282952) |
| 48 | `Siegmund1976` | 1976 | 10.1214/aos/1176343541 | V2 | Project Euclid; Scilit |
| 49 | `Sadowsky1996` | 1996 | — | V1 | Project Euclid PDF |
| 50 | `AG2007` | 2007 | 10.1007/978-0-387-69033-9 | V2 | Springer link |
| 51 | `LR1980` | 1980 | 10.2307/1426607 | V2 | Cambridge PDF footer (DOI); Scilit (added 2026-11-30) |
