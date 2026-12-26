"""Generate entirely fictional participant and food records for demonstration."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("data/demo"))
    parser.add_argument("--n", type=int, default=1500)
    parser.add_argument("--seed", type=int, default=2026)
    args = parser.parse_args()
    if args.n < 200:
        parser.error("use at least 200 synthetic records for model stability")
    rng = np.random.default_rng(args.seed)
    n = args.n
    participant_id = [f"SYN-{i:05d}" for i in range(n)]
    age = rng.integers(18, 81, n)
    smoker = rng.binomial(1, 0.22, n)
    inactive = rng.binomial(1, 0.40, n)
    upf = rng.uniform(0.02, 0.98, n)
    total = rng.uniform(1200, 3200, n)
    logits = -2.0 + 0.8 * upf + 0.015 * (age - 40) + 0.5 * smoker + 0.35 * inactive
    elevated = rng.binomial(1, 1 / (1 + np.exp(-logits)))
    hscrp = np.where(elevated == 1, rng.uniform(3, 12, n), rng.uniform(0.1, 2.99, n))
    participants = pd.DataFrame({"participant_id": participant_id, "age_years": age,
                                 "hscrp_mg_l": hscrp, "current_smoker": smoker, "inactive": inactive})
    rows = []
    for i, pid in enumerate(participant_id):
        rows.append((pid, total[i] * upf[i], 4))
        for group, share in zip([1, 2, 3], [0.65, 0.10, 0.25]):
            rows.append((pid, total[i] * (1 - upf[i]) * share, group))
    foods = pd.DataFrame(rows, columns=["participant_id", "energy_kcal", "nova_group"])
    args.out.mkdir(parents=True, exist_ok=True)
    participants.to_csv(args.out / "participants.csv", index=False)
    foods.to_csv(args.out / "foods.csv", index=False)
    print(f"Generated {n} synthetic participants and {len(foods)} fictional food rows in {args.out}")


if __name__ == "__main__":
    main()
