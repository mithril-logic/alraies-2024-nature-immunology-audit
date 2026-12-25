#!/usr/bin/env python3
"""
Reproducible source-data audit of Alraies et al., Nature Immunology (2024),
doi:10.1038/s41590-024-01856-3, Fig. 3d (DMSO 3 um) vs Fig. 3i (ArpinWT 3 um).

Usage (from the repository root):
    python3 scripts/reproduce.py            # verify checksums, recompute every reported number

Exit status is 0 only if every check passes. Requires: openpyxl
Author: lordmaster (mithril-logic)
"""
import hashlib
import os
import sys

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
XLSX = os.path.join(DATA, "41590_2024_1856_MOESM10_ESM.xlsx")

FAILURES = []
N_CHECKS = 0


def check(label, condition, detail=""):
    global N_CHECKS
    N_CHECKS += 1
    status = "PASS" if condition else "FAIL"
    if not condition:
        FAILURES.append(label)
    print(f"  [{status}] {label}" + (f"  -> {detail}" if detail else ""))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("Checksums")
    with open(os.path.join(DATA, "SHA256SUMS")) as f:
        for line in f:
            h, name = line.split()
            check(f"SHA-256 of {name}", sha256(os.path.join(DATA, name)) == h)

    wb = openpyxl.load_workbook(XLSX)
    d, h = wb["fig3d"], wb["fig3h"]

    print("\nLabels")
    check("sheet fig3d column A header is 'DMSO'", d["A1"].value == "DMSO", repr(d["A1"].value))
    check("sheet fig3h column C header is 'ArpinWT'", h["C1"].value == "ArpinWT", repr(h["C1"].value))

    block1 = [d.cell(r, 1).value for r in range(2, 48)]
    block1 = [v for v in block1 if isinstance(v, (int, float))]
    dmso2 = [d.cell(r, 1).value for r in range(49, 124)]
    arpin = [h.cell(r, 3).value for r in range(2, 77)]

    print("\nCounts")
    check("fig3d DMSO has a first block of 46 numeric values (rows 2-47)", len(block1) == 46, str(len(block1)))
    check("fig3d DMSO has a second block of 75 numeric values (rows 49-123)",
          len(dmso2) == 75 and all(isinstance(v, (int, float)) for v in dmso2), str(len(dmso2)))
    check("legend n for DMSO (3 um) in Fig. 3d is 121 = 46 + 75", len(block1) + len(dmso2) == 121)
    check("fig3h column C (ArpinWT) has 75 numeric values (rows 2-76)",
          len(arpin) == 75 and all(isinstance(v, (int, float)) for v in arpin))
    formulas = [c.coordinate for ws in (d, h) for row in ws.iter_rows() for c in row
                if isinstance(c.value, str) and c.value.startswith("=")]
    check("sheets fig3d and fig3h contain no formulas", not formulas, str(formulas))

    print("\nComparison, row by row")
    same = [i for i, (a, b) in enumerate(zip(dmso2, arpin)) if a == b]
    diff = [(i, a, b) for i, (a, b) in enumerate(zip(dmso2, arpin)) if a != b]
    for i, a, b in diff:
        print(f"  differs at position {i + 1}: fig3d row {49 + i} = {a}, fig3h row {2 + i} = {b}")
    check("73 of 75 values are identical in the same row order", len(same) == 73, f"{len(same)}/75")
    check("exactly two positions differ", len(diff) == 2)
    check("the differing positions are the only two ArpinWT values above 100",
          sorted(b for _, _, b in diff) == sorted(v for v in arpin if v > 100),
          f"ArpinWT values > 100: {[v for v in arpin if v > 100]}")
    check("in fig3d those two positions read 99.99 and 99.829",
          sorted(a for _, a, _ in diff) == [99.829, 99.99])
    check("no value in the fig3d second block exceeds 100", max(dmso2) <= 100, f"max {max(dmso2)}")
    check("the replacement values are not a uniform clip to 100 (they differ from each other)",
          len({a for _, a, _ in diff}) == 2)
    check("the first DMSO block does not match the ArpinWT block (control)",
          sum(1 for a, b in zip(block1, arpin) if a == b) < 5)

    # Impact on Fig. 3d distribution and CK666 sample count
    import statistics
    ck_raw = [d.cell(r, 2).value for r in range(2, d.max_row + 1) if d.cell(r, 2).value is not None]
    ck_num = [v for v in ck_raw if isinstance(v, (int, float))]
    ck_str = [v for v in ck_raw if not isinstance(v, (int, float))]
    med_b1 = statistics.median(block1)
    med_b2 = statistics.median(dmso2)
    med_all = statistics.median(block1 + dmso2)
    med_ck = statistics.median(ck_num)
    arpin_3rd = sorted(arpin)[-3]

    print("\nImpact on Fig. 3d distributions & CK666 count")
    print(f"  DMSO block 1 (n={len(block1)}): median={med_b1:.2f}, max={max(block1):.3f}")
    print(f"  DMSO block 2 / ArpinWT (n={len(dmso2)}): median={med_b2:.2f}, max={max(dmso2):.3f}")
    print(f"  DMSO combined (n={len(block1)+len(dmso2)}): median={med_all:.2f}")
    print(f"  CK666 numeric (n={len(ck_num)}): median={med_ck:.2f}, max={max(ck_num):.3f}; non-numeric: {ck_str}")
    check("DMSO block 1 median is 15.49 (max 28.349)", abs(med_b1 - 15.49) < 0.01 and abs(max(block1) - 28.349) < 1e-6,
          f"median={med_b1:.2f}, max={max(block1):.3f}")
    check("DMSO block 2 (reused ArpinWT) median is 57.09", abs(med_b2 - 57.09) < 0.01, f"median={med_b2:.2f}")
    check("Splicing block 2 triples the combined DMSO median to 47.63", abs(med_all - 47.63) < 0.01 and med_all > 3 * med_b1,
          f"ratio={med_all / med_b1:.2f}x")
    check("CK666 numeric median is 12.53 (max 25.642)", abs(med_ck - 12.53) < 0.01 and abs(max(ck_num) - 25.642) < 1e-6,
          f"median={med_ck:.2f}, max={max(ck_num):.3f}")
    check("CK666 column has 45 numeric + 2 asterisk-flagged strings = 47 rows (vs legend n=64)",
          len(ck_num) == 45 and ck_str == ["76,693*", "81,246*"], f"45 numeric + {ck_str}")
    check("3rd-largest ArpinWT value is 89.391 (matching Published Fig. 3i top whisker < 100)",
          abs(arpin_3rd - 89.391) < 1e-6, f"{arpin_3rd}")

    if "--figures" in sys.argv:
        make_fig2(block1, dmso2, ck_num)

    print(f"\n{N_CHECKS - len(FAILURES)}/{N_CHECKS} checks passed")
    return 1 if FAILURES else 0


def make_fig2(block1, dmso2, ck_num):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from PIL import Image

    figs = os.path.join(ROOT, "figures")
    os.makedirs(figs, exist_ok=True)
    im = Image.open(os.path.join(DATA, "41590_2024_1856_Fig3_HTML.jpg")).convert("RGB")
    w, h = im.size
    crop_d = im.crop((int(w * 0.20), int(h * 0.26), int(w * 0.41), int(h * 0.495)))
    crop_i = im.crop((int(w * 0.29), int(h * 0.77), int(w * 0.49), int(h * 1.00)))

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.2, 5.2), dpi=160,
                                        gridspec_kw={"width_ratios": [1.0, 1.0, 1.65]})
    ax1.imshow(crop_d)
    ax1.set_title("A. Published Fig. 3d\nTwo edited dots sit right at 100;\nbimodal split in DMSO", fontsize=9.8, fontweight="bold")
    ax1.axis("off")

    ax2.imshow(crop_i)
    ax2.set_title("B. Published Fig. 3i\nArpinWT (3 µm) whisker stops at ~89.4\n(two >100 values omitted)", fontsize=9.8, fontweight="bold")
    ax2.axis("off")

    rng = np.random.default_rng(0)
    groups = [
        ("DMSO\nblock 1\n(n=46)", block1, "#4c72b0"),
        ("DMSO block 2\n(= ArpinWT)\n(n=75)", dmso2, "#c44e52"),
        ("DMSO\ncombined\n(n=121)", block1 + dmso2, "#8172b3"),
        ("CK666\nnumeric\n(n=45)", ck_num, "#8c8c8c"),
    ]
    for idx, (lab, vals, col) in enumerate(groups):
        xs = idx + rng.uniform(-0.18, 0.18, size=len(vals))
        ax3.scatter(xs, vals, s=16, color=col, alpha=0.7, edgecolors="none")
        med = float(np.median(vals))
        ax3.plot([idx - 0.28, idx + 0.28], [med, med], color="black", lw=2.3, zorder=5)
        ax3.text(idx, max(vals) + 3.0, f"med {med:.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax3.axhline(100, color="#c44e52", ls=":", lw=1.1)
    ax3.set_xticks(range(len(groups)))
    ax3.set_xticklabels([g[0] for g in groups], fontsize=9)
    ax3.set_ylim(0, 112)
    ax3.set_ylabel("cPLA2 nuclear mean intensity (Source Data)")
    ax3.set_title("C. Splicing the 75 ArpinWT cells triples\nthe DMSO median (15.5 → 47.6)", fontsize=9.8, fontweight="bold")
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    fig.suptitle("Alraies et al., Nature Immunology (2024) | Published Fig. 3d vs Fig. 3i & block-level impact",
                 fontsize=11.5, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    out = os.path.join(figs, "fig2_published_and_blocks.png")
    fig.savefig(out)
    plt.close(fig)
    print(f"  wrote {out}")


if __name__ == "__main__":
    sys.exit(main())
