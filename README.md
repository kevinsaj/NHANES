# NHANES UPF–hs-CRP Toolkit

An open-source research companion for studying dietary processing and inflammatory biomarkers with reproducible Python and R workflows. This repository provides reusable food-energy aggregation, input validation, exposure grouping, a regression example, and a fully synthetic demonstration.

## What it does

- Converts food-level energy records with **preassigned NOVA groups** into participant-level ultra-processed food (UPF) energy percentages.
- Validates food records and participant covariates, and creates fixed-width UPF exposure groups.
- Demonstrates an adjusted logistic regression of elevated high-sensitivity C-reactive protein (hs-CRP, ≥3 mg/L) on UPF exposure, age, smoking, and physical activity.
- Produces machine-readable analysis tables with a deterministic synthetic dataset; no participant data are distributed.
- Includes a parallel base-R analysis script and Python unit tests.

## Related publication

Sajan K, Anthireddy N, Matarazzo A, Furtado C, Hennekens CH, Ferris A. Ultra-processed foods and increased high sensitivity C-reactive protein. *The American Journal of Medicine*. 2025;138(12):1742–1745. doi: [10.1016/j.amjmed.2025.08.016](https://doi.org/10.1016/j.amjmed.2025.08.016). [PubMed PMID 40912444](https://pubmed.ncbi.nlm.nih.gov/40912444/).

The published study examined UPF energy intake and hs-CRP in a nationally representative NHANES sample of 9,254 individuals. Its public abstract reports NOVA-based exposure classification and logistic regression using Python 3.12 and statsmodels. This project is motivated by that work and is intended to make a related analysis workflow accessible to other researchers.

**Scope and provenance:** This is a newly written companion toolkit, not the original archived analysis code of the article, and its synthetic outputs do not reproduce the publication's numerical findings. The example below uses an unweighted logistic model and reports odds ratios (ORs), not the relative risks reported in the paper. A complete NHANES replication requires the original analytic code, exact selection and recoding rules, dietary linkage, validated NOVA mapping, survey weights, and the published estimand. See [provenance](docs/PROVENANCE.md) and [NHANES integration notes](docs/NHANES.md).

## Quick start

Requires Python 3.11 or newer. From the repository root:

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
python scripts/generate_demo.py --out data/demo
python -m upf_hscrp --foods data/demo/foods.csv \
  --participants data/demo/participants.csv --out results/demo
python -m unittest discover -s tests -v
```

The demonstration creates `results/demo/analysis.csv`, `group_summary.csv`, and `odds_ratios.csv`. These results are synthetic, generated for software verification, and must not be interpreted as evidence about human health.

### R cross-check (optional)

The Python and R workflows share the same analysis-ready CSV. With R installed, run:

```bash
Rscript scripts/analyze_demo.R results/demo/analysis.csv results/demo/r_odds_ratios.csv
```

The R script uses base R `glm(..., family=binomial())`. Both implementations report adjusted ORs and Wald confidence intervals for the illustrative model.

## Input schema

The toolkit accepts two CSV files. A food-level input is one row per reported food with a participant ID, energy in kcal, and a **previously assigned** NOVA group. The participant-level input is one row per participant with hs-CRP, age, current-smoking status, and inactivity status. Read [the data dictionary](docs/DATA_DICTIONARY.md) before adapting your own data. The toolkit does not itself classify foods into NOVA categories.

For real NHANES analyses, obtain the relevant public-use files through the [CDC NHANES portal](https://www.cdc.gov/nchs/nhanes/), verify the appropriate analytic weights and design variables in the cycle documentation, and implement the study-specific harmonization separately. Do not upload restricted or identifiable records.

## Repository layout

```text
src/upf_hscrp/        Reusable validation, aggregation, modeling, and CLI
scripts/             Synthetic data generator and R cross-check
tests/               Deterministic unit and integration tests
docs/                Data dictionary, methods integration, provenance
data/                Instructions; no human participant records
.github/workflows/   Automated Python and R checks
```

## Contributing

Contributions that improve survey-aware analysis, documentation, reproducibility, or input validation are welcome. Please include a test or minimal synthetic example with substantive changes. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citation and license

For research use, cite both the relevant published study (above) and the repository version used. GitHub's citation metadata is in `CITATION.cff`. Toolkit code is offered under the MIT License, subject to the repository publisher's review and authority to release it. The journal article and third-party datasets retain their own terms.

This software is intended for research and education, not for individual clinical decisions.
