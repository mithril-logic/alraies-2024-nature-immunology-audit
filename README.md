# Source-data audit of Alraies et al., *Nature Immunology* (2024): Fig. 3d vs Fig. 3i

**Author:** lordmaster (mithril-logic)

This repository documents an anomaly in the publisher-hosted source data of one *Nature Immunology* paper. Every number below is computed directly from the unmodified files bundled in [`data/`](data/), and every claim is re-checked by [`scripts/reproduce.py`](scripts/reproduce.py). The observations describe the published data and figure; they do not attribute intent to any individual.

## Paper

**Alraies et al., *Nature Immunology* (2024).** "Cell shape sensing licenses dendritic cells for homeostatic migration to lymph nodes."
Alraies Z, Rivera CA, Delgado MG, et al., Lennon-Duménil AM.
*Nature Immunology* 25, 1193-1206 (2024). DOI: [10.1038/s41590-024-01856-3](https://doi.org/10.1038/s41590-024-01856-3) (PMID 38834865, PMC11224020).

## Summary

In the Source Data for Fig. 3, the second block of the `DMSO` column of sheet `fig3d` (75 cells) matches column C (`ArpinWT`) of sheet `fig3h` (75 cells) in 73 of 75 rows, in the same row order. The two rows that differ are exactly the two `ArpinWT` values above 100 (100.906 and 105.826), which appear in `fig3d` as 99.99 and 99.829.

Sheet `fig3h` corresponds to published Fig. 3i: its column C has 75 values, matching the legend's "n = 75 cells in Arpin WT at 3 µm" for Fig. 3i. Sheet `fig3d` corresponds to published Fig. 3d, whose legend gives "n = 121 cells in DMSO (3 µm)"; the `DMSO` column holds 46 + 75 = 121 values. The Fig. 3 legend does not say that cells from the Arpin experiment were also used in the CK666 experiment.

## What the source data show

File `41590_2024_1856_MOESM10_ESM.xlsx`. Sheets `fig3d` and `fig3h` contain no formulas.

| Position | fig3d `DMSO`, rows 49-123 | fig3h `ArpinWT` (column C), rows 2-76 |
|---:|---:|---:|
| 2 | 99.99 | 100.906 |
| 7 | 99.829 | 105.826 |
| other 73 positions | identical | identical |

* 73 of 75 values are identical, in the same order.
* The only two `ArpinWT` values above 100 are the two that differ.
* The two replacement values are different from each other, so they are not the result of capping every value at 100.
* The largest value in the second `DMSO` block is 99.99.
* The first `DMSO` block (46 cells) does not match the `ArpinWT` block.

![Fig. 3d vs Fig. 3i source data](figures/fig1_fig3d_vs_fig3i.png)

## What the published figure shows & impact on Fig. 3d

1. **The edited values appear in Published Fig. 3d.** Published Fig. 3d (`DMSO 3 µm`, y-axis `0–100`) visibly plots **two dots right at the `100` ceiling** (`99.99` and `99.829`), confirming the published figure itself was plotted from the altered numbers rather than this being only a spreadsheet upload artifact. By contrast, Published Fig. 3i (`ArpinWT 3 µm`, y-axis `0–150`) stops its top whisker at `~89.4` (matching the 3rd-largest value, `89.391`), omitting both values above `100`.
2. **Splicing the 75 `ArpinWT` cells triples the `DMSO` median.** The two blocks in Fig. 3d `DMSO` have completely different distributions:
   - **Block 1 (`n = 46`, unique to `fig3d`):** median **`15.49`**, max `28.35` — barely above `CK666` (numeric `n = 45`, median **`12.53`**, max `25.64`).
   - **Block 2 (`n = 75`, reused from `ArpinWT`):** median **`57.09`**, range `19.56–99.99`.
   - Combining them produces the visibly bimodal distribution in Published Fig. 3d and **triples the `DMSO` median from `15.49` to `47.63`**.
3. **Sample-size discrepancy in `CK666`.** The Fig. 3d legend states `n = 64 cells in CK666 (3 µm)`, whereas column B of `fig3d` holds only `45` numeric values plus `2` asterisk-flagged text cells (`76,693*`, `81,246*`) = `47` non-empty rows.

![Published Fig. 3d vs 3i and block distributions](figures/fig2_published_and_blocks.png)

## Interpretation

Reusing one control batch across panels can be legitimate when disclosed and comparable. Here, however, (a) the Fig. 3 legend does not disclose sharing between panels d and i, (b) the reused 75-cell `ArpinWT` block has a 3.7× higher median (`57.09` vs `15.49`) than the 46-cell `DMSO` block it was appended to—driving most of the apparent `DMSO` vs `CK666` separation in Published Fig. 3d—and (c) the only two `ArpinWT` values above `100` (`100.906` and `105.826`) were replaced by two distinct values just below `100` (`99.99` and `99.829`) and plotted right at the `100` y-axis ceiling of Published Fig. 3d. These points require explanation and the underlying raw imaging measurements from the authors.

## Novelty

As of 24 December 2026, Crossref lists no correction or retraction for this DOI. Web searches found no public report of this overlap. PubPeer could not be checked directly because its pages return a JavaScript challenge, so novelty on PubPeer is unconfirmed.

## Data files

See [`data/MANIFEST.md`](data/MANIFEST.md) for file descriptions, sizes, SHA-256 checksums and official URLs.

## Reproducing

```bash
git clone https://github.com/mithril-logic/alraies-2024-nature-immunology-audit
cd alraies-2024-nature-immunology-audit
pip install -r scripts/requirements.txt
python3 scripts/reproduce.py             # verifies checksums and recomputes every number above
python3 scripts/reproduce.py --figures   # also regenerates figures/fig2_published_and_blocks.png
```

The script exits with status 0 only if all 23 checks pass, and prints `23/23 checks passed`. Only `openpyxl` is needed for the checks (`matplotlib`, `numpy`, and `Pillow` for `--figures`).

## Repository layout

```
README.md                 this write-up
figures/                  evidence figure
scripts/reproduce.py      verification script
scripts/requirements.txt  Python dependencies
data/                     unmodified source files
data/MANIFEST.md          file list, descriptions, sizes, SHA-256, official URLs
data/SHA256SUMS           SHA-256 checksums of the bundled files
```

## Licence note

The bundled source files are unmodified copies of the publisher's and PMC's files for the article, included for criticism and review. The image in `figures/` is a plot computed from those files.
