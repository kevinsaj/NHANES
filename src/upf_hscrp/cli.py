"""Command-line interface for the companion workflow."""
import argparse
from pathlib import Path
import pandas as pd
from .core import prepare_analysis, summarize_groups, adjusted_logistic


def main(argv=None):
    parser = argparse.ArgumentParser(description="Illustrative UPF and hs-CRP analysis (unweighted).")
    parser.add_argument("--foods", type=Path, required=True)
    parser.add_argument("--participants", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        foods = pd.read_csv(args.foods, dtype={"participant_id": str})
        participants = pd.read_csv(args.participants, dtype={"participant_id": str})
        analysis = prepare_analysis(foods, participants)
        summary = summarize_groups(analysis)
        model = adjusted_logistic(analysis)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    args.out.mkdir(parents=True, exist_ok=True)
    analysis.to_csv(args.out / "analysis.csv", index=False)
    summary.to_csv(args.out / "group_summary.csv", index=False)
    model.to_csv(args.out / "odds_ratios.csv", index=False)
    print(f"Wrote analysis for {len(analysis)} participants to {args.out}")
    print("Unweighted illustration only; not a complex-survey estimate or paper replication.")
