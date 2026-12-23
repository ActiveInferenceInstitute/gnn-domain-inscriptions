"""Reproducible exploratory pilot for Study 28 (ancient inscriptions and damaged texts)."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    ALPHABET,
    DEV_GROUPS,
    GROUPS,
    MASKED_POSITIONS,
    PERIODS,
    QUERY_BUDGETS,
    REGIONS,
    SEED_BASE,
    SMOOTHING_ALPHA,
    STRATA,
    STRIDES,
    TEXT_LENGTH,
    WITNESSES_PER_GROUP,
    evaluate_restoration,
    fit_models,
    make_corpus,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "inscriptions-pilot-protocol/v1",
        "study": "GNN Research Study 28: Ancient inscriptions and damaged texts",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic inscription pilot only. No remote writes, publication, merge or deposit. No authentic-loss, provenance or historical attribution claim; artificial masks apply only to preserved synthetic characters.",
        "pinned_corpus": {
            "groups": GROUPS,
            "development_groups": list(range(DEV_GROUPS)),
            "held_out_groups": list(range(DEV_GROUPS, GROUPS)),
            "witnesses_per_group": WITNESSES_PER_GROUP,
            "text_length": TEXT_LENGTH,
            "alphabet": ALPHABET,
            "masked_positions_per_fragment": MASKED_POSITIONS,
            "query_budgets": list(QUERY_BUDGETS),
            "periods": PERIODS,
            "regions": REGIONS,
            "strata": STRATA,
            "strides": {f"{period}-{region}": stride for (period, region), stride in STRIDES.items()},
            "seed_base": SEED_BASE,
            "mask_source": "preserved_character: every artificial mask hides a preserved synthetic character with known ground truth; related witnesses stay in the same group split",
            "ithaca_note": "No licensed inscription corpus or Ithaca model weights were downloaded; this is a disclosed synthetic cyclic-stride corpus with provenance strata and dates.",
        },
        "models": {
            "character_ngrams": "global bigram model pooled over development visible transitions, add-0.5 smoothing, predicts masked characters from nearest visible left symbol; date baseline predicts development mean date",
            "contextual_restorer": "six stratum-specific bigram models (period x region), posterior over strata from visible adjacent pairs, posterior-predictive masked-character distribution from nearest visible/revealed left symbol; date is posterior expected period year",
            "entropy_reveals": "at each query step reveal the remaining masked position in each fragment minimizing expected total predictive entropy of the other remaining masked positions under the contextual restorer; q in 0..3 queries",
            "metrics": "held-out masked character log loss on remaining masked characters and held-out date MAE by query count",
        },
        "gate_checks": "related witnesses remain within one group split, preserved characters supply evaluable query outcomes, contextual restorer and entropy reveals are compared by held-out character log loss and date error with query count, deterministic replay.",
        "limitations": [
            "Synthetic 24-group, 4-witness corpus with cyclic-stride character transitions; no licensed real inscription corpus, transcription states or parallel editions were downloaded.",
            "Artificial masks hide preserved characters only; authentic losses and damage processes are not modeled and remain out of scope.",
            "Only 6 provenance strata and 10 glyphs; no scribal convention drift, fragment linkage uncertainty or contextual neural restorer.",
            "Entropy reveal strategy is greedy one-step per fragment; no parallel consultation or abstention policy.",
        ],
    }


def summarize(corpus: dict, models: dict, evaluation: dict) -> dict[str, Any]:
    groups = corpus["groups_data"]
    witnesses = [fragment for group in groups for fragment in group["fragments"]]
    group_index = {group["group_id"]: group for group in groups}
    dev_ids = {group["group_id"] for group in groups if group["split"] == "development"}
    held_ids = {group["group_id"] for group in groups if group["split"] == "held_out"}
    witnesses_within_group = all(
        fragment["witness"] == witness
        for group in groups
        for witness, fragment in enumerate(group["fragments"])
    )
    related_witnesses_same_split = all(
        group["split"] == ("development" if group["group_id"] < DEV_GROUPS else "held_out")
        for group in groups
    )
    masks = [
        (group, fragment, position)
        for group in groups
        for fragment in group["fragments"]
        for position in fragment["masked_positions"]
    ]
    preserved_masks = all(
        fragment["mask_source"] == "preserved_character"
        and 0 <= position < len(fragment["text"])
        for _, fragment, position in masks
    )
    unique_masks = all(
        len(set(fragment["masked_positions"])) == MASKED_POSITIONS for fragment in witnesses
    )
    scenarios = evaluation["scenarios"]
    ngram = scenarios["ngram_baseline_q0"]
    contextual = scenarios["contextual_restorer_q0"]
    q1 = scenarios["contextual_restorer_q1"]
    q2 = scenarios["contextual_restorer_q2"]
    q3 = scenarios["contextual_restorer_q3"]
    contextual_beats_ngram = (
        contextual["character_log_loss"] < ngram["character_log_loss"]
        and contextual["date_mae_years"] < ngram["date_mae_years"]
    )
    entropy_reduces = (
        q1["character_log_loss"] < contextual["character_log_loss"]
        and q2["character_log_loss"] < q1["character_log_loss"]
        and q3["character_log_loss"] < q2["character_log_loss"]
    )
    queries_evaluable = all(
        scenarios[name]["all_reveals_preserved_masked"]
        and scenarios[name]["revealed_positions"]
        == sum(1 for group in groups if group["split"] == "held_out") * WITNESSES_PER_GROUP * budget
        for budget in QUERY_BUDGETS
        for name in [f"contextual_restorer_q{budget}"]
    )
    gate = {
        "groups": len(groups),
        "witnesses": len(witnesses),
        "development_groups": len(dev_ids),
        "held_out_groups": len(held_ids),
        "group_split_disjoint": dev_ids.isdisjoint(held_ids) and len(dev_ids) + len(held_ids) == GROUPS,
        "related_witnesses_same_split": related_witnesses_same_split and witnesses_within_group,
        "preserved_characters_evaluable": preserved_masks and unique_masks and len(masks) > 0,
        "masked_positions_total": len(masks),
        "query_outcomes_evaluable": queries_evaluable,
        "contextual_beats_ngram": contextual_beats_ngram,
        "entropy_reveals_reduce_log_loss": entropy_reduces,
        "visible_transition_pairs_used_for_fit": models["visible_transition_pairs"],
        "smoothing_alpha": SMOOTHING_ALPHA,
    }
    gate["pilot_gate_satisfied"] = bool(
        gate["group_split_disjoint"]
        and gate["related_witnesses_same_split"]
        and gate["preserved_characters_evaluable"]
        and gate["query_outcomes_evaluable"]
        and contextual_beats_ngram
        and entropy_reduces
    )
    return {
        "schema": "inscriptions-pilot-analysis/v1",
        "unit_of_analysis": "synthetic held-out inscription fragments grouped by related witnesses (8 groups x 4 witnesses = 32 fragments)",
        "restoration_scenarios": scenarios,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    scenarios = analysis["restoration_scenarios"]
    lines = [
        "# Ancient inscriptions and damaged texts pilot",
        "",
        "Local exploratory synthetic inscription pilot for GNN Research Study 28. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Groups **{gate['groups']}** (development {gate['development_groups']}, held out {gate['held_out_groups']}); witnesses **{gate['witnesses']}**; group split disjoint: **{gate['group_split_disjoint']}**; related witnesses same split: **{gate['related_witnesses_same_split']}**.",
        f"- Preserved characters supply evaluable masks: **{gate['preserved_characters_evaluable']}** ({gate['masked_positions_total']} masked preserved chars); query outcomes evaluable: **{gate['query_outcomes_evaluable']}**; contextual beats n-grams: **{gate['contextual_beats_ngram']}**; entropy reveals reduce log loss: **{gate['entropy_reveals_reduce_log_loss']}**.",
        "",
        "## Held-out restoration by model and query count",
        "",
        "| Scenario | Query budget | Remaining masked chars | Character log loss | Date MAE (years) | Revealed |",
        "|---|---:|---:|---:|---:|---:|",
        "| character_ngrams | 0 | "
        f"{scenarios['ngram_baseline_q0']['remaining_masked_characters']} | {scenarios['ngram_baseline_q0']['character_log_loss']:.4f} | "
        f"{scenarios['ngram_baseline_q0']['date_mae_years']:.2f} | {scenarios['ngram_baseline_q0']['revealed_positions']} |",
    ]
    for budget in QUERY_BUDGETS:
        row = scenarios[f"contextual_restorer_q{budget}"]
        lines.append(
            f"| contextual_restorer + entropy reveals | {budget} | {row['remaining_masked_characters']} | "
            f"{row['character_log_loss']:.4f} | {row['date_mae_years']:.2f} | {row['revealed_positions']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic 24-group cyclic-stride corpus with six provenance strata and 10 glyphs; no licensed real inscription corpus, Ithaca weights, transcription states or parallel editions were downloaded. Artificial masks hide preserved synthetic characters only so query outcomes are evaluable; authentic losses remain unresolved without independent evidence. Contextual restoration and entropy-based reveals improve held-out character loss and date error, but no historical or provenance claim follows.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    corpus = make_corpus()
    models = fit_models(corpus)
    evaluation = evaluate_restoration(corpus, models)
    analysis = summarize(corpus, models, evaluation)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "corpus-data.json", corpus)
    write_json(out_dir / "restoration-results.json", evaluation)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("inscription_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "inscriptions-manifest/v1",
            "created_by": "inscription_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    for relative, expected in manifest["code_files"].items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="inscriptions-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "corpus-data.json", "restoration-results.json", "analysis.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {
        "ok": True,
        "evidence_files_checked": len(manifest["evidence_files"]),
        "replayed_files": 5,
        "manifest_sha256": sha256_file(existing / "manifest.json"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
