# Manuscript source register

GitHub main HEAD was retrieved on 18 December 2026: `90eaed73f7d832386f04ab9000c46c0f7a890479`. The eight archived dataset/result files below were retrieved by path at that exact ref; local copies were checked using Git blob object SHA-1 against the corresponding GitHub file receipts. These object identities demonstrate correspondence to the archived source, not independent scientific validation.

| Path relative to repository root | Git blob SHA-1 |
|---|---|
| `06_Research_Programme/results_R2c/summary.json` | bf4a060698ad2aa00cd47fcc0c731e495ce33d57 |
| `02_Digital_Inclusion/R4a/data/internet_use_snapshot.csv` | 9994f7a2f09a193042ad5f4970a559a6dc5f54a0 |
| `02_Digital_Inclusion/R4a/results/summary.json` | f2cde590b6412df26515f2b373a76a82e0474ecd |
| `03_Cybersecurity/R5d/results/summary.json` | f8311876b9e68e58546e93784800eb12ce7544e2 |
| `04_Innovation_Ecosystems/R6a/results/summary.json` | f76bcb4ded3420d1ba8cb782ce3835628a44f1d0 |
| `04_Innovation_Ecosystems/R6a/data/gii2026.csv` | e334b6974d9d5cbcbb1f734f7f0c7e1f546976ca |
| `05_Shared_Infrastructure/R7a/results/summary.json` | 53fa86ee2ae2b1e6d7e96034e7a2f355787759e2 |
| `05_Shared_Infrastructure/R7a/validation/integrity_stress.json` | e52e1e3d73ab17994831badb32f8cce581264eab |

To recreate the charts, from a clean source-pinned clone with Python and matplotlib 3.10.8 installed:

```powershell
py -3.11 06_Research_Programme/R7a_Manuscript/generate_figures.py --repo . --out 06_Research_Programme/R7a_Manuscript/figures
```

NumPy and matplotlib must be installed in an isolated environment; use the interpreter for that environment if not using the Python launcher. Do not install or change dependencies in existing Bridgewell model environments. Rendering may vary by fonts and platform; numeric data originate from the pinned files. Figure 7 depicts the proposed split, no model output. The PDF and HTML are static working manuscript views, not a new computation or live dataset refresh. No R7b result exists in this release.

The public observation provenance and limitations are in R4a/data/SOURCES.md and R6a/data/SOURCES.md; consult those registers before redistribution. The charts are newly generated from the archived summaries and public rounded observations.
