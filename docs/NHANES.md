# Adapting the toolkit for NHANES

The CDC/NCHS National Health and Nutrition Examination Survey (NHANES) offers public-use demographic, dietary, exam, laboratory, and questionnaire data: https://www.cdc.gov/nchs/nhanes/ .

## Before analyzing real data

1. Identify and document the survey cycle(s), eligible participants, exact dietary recall day(s), exclusions, and laboratory eligibility requirements.
2. Obtain relevant public-use files and read each codebook. Use a reproducible, reviewed merge across survey components by participant identifier. Check duplicates and attrition after every step.
3. Use a validated and appropriately licensed NOVA food-code mapping for the exact food survey cycle. Retain mapping version, classification decisions, and unresolved codes. The companion toolkit accepts *already classified* records only.
4. Resolve energy weighting across dietary recall days and select a consistent dietary denominator; do not treat missing foods as non-UPF.
5. Verify hs-CRP units, laboratory handling, smoking and physical activity questionnaire definitions, and missingness/exclusion rules. Preserve the raw-to-derived transformation history.
6. Identify the correct survey weight, strata, and PSU variables for the combination of survey components. Consult cycle-specific NHANES analytical guidance. Implement complex-survey design and any multi-cycle adjustments explicitly; the software here does not do so.
7. Pre-specify the estimand (e.g., odds ratio versus prevalence/risk ratio), confounder adjustment, confidence intervals, and sensitivity analyses. Confirm that the fitted model estimates that quantity.
8. For an exact publication reproduction, compare the reproduced cohort and estimates against the original frozen analytic data and original scripts. Do not tune the synthetic example or adapt the methods just to match published values.

## Data availability

Only fictional rows created by `scripts/generate_demo.py` are used here. Keep real data out of this repository unless you have verified redistribution terms and there is a clear scientific reason to distribute them; never commit restricted or identifiable data.
