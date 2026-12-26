# Data dictionary

## Food-level input: `foods.csv`

| Column | Type | Description |
|---|---|---|
| `participant_id` | string | ID shared with participant input; repeated across food rows |
| `energy_kcal` | nonnegative number | Energy assigned to an individual food row |
| `nova_group` | integer, 1–4 | Preassigned NOVA class: 1 unprocessed/minimally processed, 2 processed culinary ingredients, 3 processed, 4 ultra-processed |

Total energy is the sum across all four groups. UPF energy is the sum for group 4. Percentage = 100 × UPF energy / total energy. Every participant must have positive total energy. The toolkit rejects missing, unknown, or invalid group and energy values rather than silently assigning or excluding them. It does not validate whether individual food classifications are correct.

## Participant input: `participants.csv`

| Column | Type | Description |
|---|---|---|
| `participant_id` | unique string | Participant ID, one row per person |
| `age_years` | numeric, 0–120 | Age in years; model uses units of ten years |
| `hscrp_mg_l` | nonnegative number | High-sensitivity C-reactive protein in mg/L |
| `current_smoker` | 0 or 1 | Study-specific binary current-smoking indicator |
| `inactive` | 0 or 1 | Study-specific binary physical-inactivity indicator |

The two files must have identical participant ID sets. Eligibility filters, multi-day dietary aggregation, missingness decisions, and real-world indicator coding must be completed upstream according to the study's protocol.

## Output

`analysis.csv` contains input covariates plus `total_kcal`, `upf_kcal`, `upf_percent`, `upf_band` (0–<20, 20–<40, 40–<60, 60–<80, or 80–100), and `elevated_hscrp` (1 if hs-CRP ≥3 mg/L; otherwise 0). `group_summary.csv` provides unweighted counts and proportions. `odds_ratios.csv` contains illustrative adjusted logistic model coefficients, standard errors, ORs, 95% Wald intervals, and two-sided p-values.
