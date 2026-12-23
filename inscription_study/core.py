"""Synthetic inscription corpus, stratum models and masked-character reveal policies for Study 28."""

from __future__ import annotations

import math
import random
import statistics

SEED_BASE = 28000
GROUPS = 24
DEV_GROUPS = 16
WITNESSES_PER_GROUP = 4
TEXT_LENGTH = 20
ALPHABET = 10
MASKED_POSITIONS = 4
PERIODS = 3
REGIONS = 2
STRATA = PERIODS * REGIONS
PERIOD_YEARS = (300, 600, 900)
QUERY_BUDGETS = (0, 1, 2, 3)
SMOOTHING_ALPHA = 0.5
STRIDES = {(period, region): ((period + 1) + 5 * region) % 10 or 1 for period in range(PERIODS) for region in range(REGIONS)}


def make_corpus() -> dict:
    rng = random.Random(SEED_BASE)
    groups = []
    for group_id in range(GROUPS):
        period = rng.randrange(PERIODS)
        region = rng.randrange(REGIONS)
        stride = STRIDES[(period, region)]
        date = PERIOD_YEARS[period] + rng.randint(-50, 50)
        fragments = []
        for witness in range(WITNESSES_PER_GROUP):
            fragment_rng = random.Random(SEED_BASE + 10000 + group_id * 100 + witness)
            text = []
            current = fragment_rng.randrange(ALPHABET)
            for _ in range(TEXT_LENGTH):
                text.append(current)
                if fragment_rng.random() < 0.85:
                    next_symbol = (current + stride) % ALPHABET
                else:
                    alternatives = [symbol for symbol in range(ALPHABET) if symbol != (current + stride) % ALPHABET]
                    next_symbol = fragment_rng.choice(alternatives)
                current = next_symbol
            masked = sorted(fragment_rng.sample(range(TEXT_LENGTH), MASKED_POSITIONS))
            fragments.append(
                {
                    "witness": witness,
                    "text": text,
                    "masked_positions": masked,
                    "mask_source": "preserved_character",
                }
            )
        groups.append(
            {
                "group_id": group_id,
                "split": "development" if group_id < DEV_GROUPS else "held_out",
                "period": period,
                "region": region,
                "stratum": period * REGIONS + region,
                "stride": stride,
                "date": date,
                "fragments": fragments,
            }
        )
    return {
        "schema": "inscriptions-pilot-corpus/v1",
        "groups": GROUPS,
        "development_groups": list(range(DEV_GROUPS)),
        "held_out_groups": list(range(DEV_GROUPS, GROUPS)),
        "witnesses_per_group": WITNESSES_PER_GROUP,
        "text_length": TEXT_LENGTH,
        "alphabet": ALPHABET,
        "masked_positions_per_fragment": MASKED_POSITIONS,
        "query_budgets": list(QUERY_BUDGETS),
        "period_years": list(PERIOD_YEARS),
        "strides": {f"{p}-{r}": stride for (p, r), stride in STRIDES.items()},
        "groups_data": groups,
        "note": "artificial masks are applied only to preserved synthetic characters; authentic lacunae are out of scope",
    }


def _normalize_counts(counts: list[list[float]], alpha: float = SMOOTHING_ALPHA) -> list[list[float]]:
    probabilities = []
    for row in counts:
        total = sum(row) + alpha * ALPHABET
        probabilities.append([(value + alpha) / total for value in row])
    return probabilities


def fit_models(corpus: dict) -> dict:
    stratum_counts = [[[1.0] * ALPHABET for _ in range(ALPHABET)] for _ in range(STRATA)]
    global_counts = [[1.0] * ALPHABET for _ in range(ALPHABET)]
    pairs = 0
    for group in corpus["groups_data"]:
        if group["split"] != "development":
            continue
        stratum = group["stratum"]
        for fragment in group["fragments"]:
            masked = set(fragment["masked_positions"])
            text = fragment["text"]
            for index in range(TEXT_LENGTH - 1):
                if index in masked or index + 1 in masked:
                    continue
                left, right = text[index], text[index + 1]
                stratum_counts[stratum][left][right] += 1.0
                global_counts[left][right] += 1.0
                pairs += 1
    return {
        "stratum_transitions": [_normalize_counts(counts) for counts in stratum_counts],
        "global_transitions": _normalize_counts(global_counts),
        "visible_transition_pairs": pairs,
        "alpha": SMOOTHING_ALPHA,
    }


def stratum_log_likelihood(text: list[int], visible: set[int], stratum: int, models: dict) -> float:
    transitions = models["stratum_transitions"][stratum]
    likelihood = 0.0
    for index in range(TEXT_LENGTH - 1):
        if index in visible and index + 1 in visible:
            likelihood += math.log(transitions[text[index]][text[index + 1]])
    return likelihood


def stratum_posterior(text: list[int], visible: set[int], models: dict) -> list[float]:
    log_likelihoods = [
        stratum_log_likelihood(text, visible, stratum, models) for stratum in range(STRATA)
    ]
    maximum = max(log_likelihoods)
    weights = [math.exp(value - maximum) for value in log_likelihoods]
    total = sum(weights)
    return [weight / total for weight in weights]


def context_distribution(
    posterior: list[float],
    text: list[int],
    visible: set[int],
    position: int,
    models: dict,
    global_only: bool = False,
) -> list[float]:
    left = None
    for index in range(position - 1, -1, -1):
        if index in visible:
            left = index
            break
    if global_only:
        if left is None:
            return [1.0 / ALPHABET] * ALPHABET
        return list(models["global_transitions"][text[left]])
    if left is None:
        return [1.0 / ALPHABET] * ALPHABET
    probabilities = [0.0] * ALPHABET
    for stratum, weight in enumerate(posterior):
        row = models["stratum_transitions"][stratum][text[left]]
        for symbol in range(ALPHABET):
            probabilities[symbol] += weight * row[symbol]
    return probabilities


def entropy_bits(probabilities: list[float]) -> float:
    return -sum(p * math.log(p, 2.0) for p in probabilities if p > 1e-12)


def choose_entropy_reveal(
    posterior: list[float],
    text: list[int],
    visible: set[int],
    masked: set[int],
    revealed: set[int],
    models: dict,
) -> int:
    """Greedy entropy-based reveal: choose the masked position minimizing expected total
    predictive entropy of the remaining masked positions after observing its symbol."""
    candidates = sorted(masked - revealed)
    current_visible = visible | revealed
    best_position = candidates[0]
    best_score = None
    for position in candidates:
        probabilities = context_distribution(posterior, text, current_visible, position, models)
        expected_remaining_entropy = 0.0
        for symbol in range(ALPHABET):
            if probabilities[symbol] <= 1e-12:
                continue
            temp_text = list(text)
            temp_text[position] = symbol
            next_visible = set(current_visible)
            next_visible.add(position)
            next_posterior = stratum_posterior(temp_text, next_visible, models)
            remaining_entropy = 0.0
            for other in candidates:
                if other == position:
                    continue
                other_probs = context_distribution(
                    next_posterior, temp_text, next_visible, other, models
                )
                remaining_entropy += entropy_bits(other_probs)
            expected_remaining_entropy += probabilities[symbol] * remaining_entropy
        score = -expected_remaining_entropy
        if best_score is None or score > best_score:
            best_score = score
            best_position = position
    return best_position


def training_mean_date(corpus: dict) -> float:
    return statistics.fmean(
        group["date"] for group in corpus["groups_data"] if group["split"] == "development"
    )


def evaluate_restoration(corpus: dict, models: dict) -> dict:
    mean_date = training_mean_date(corpus)
    scenarios: dict[str, dict] = {}
    for query_budget in QUERY_BUDGETS:
        for variant in ("ngram_baseline", "contextual_restorer"):
            if variant == "ngram_baseline" and query_budget != 0:
                continue
            losses = []
            date_errors = []
            remaining_masked = 0
            reveals = []
            fragments_evaluated = 0
            for group in corpus["groups_data"]:
                if group["split"] != "held_out":
                    continue
                for fragment in group["fragments"]:
                    fragments_evaluated += 1
                    text = fragment["text"]
                    masked = set(fragment["masked_positions"])
                    visible = set(range(TEXT_LENGTH)) - masked
                    revealed: set[int] = set()
                    for _ in range(query_budget):
                        posterior = stratum_posterior(text, visible | revealed, models)
                        position = choose_entropy_reveal(
                            posterior, text, visible, masked, revealed, models
                        )
                        revealed.add(position)
                        reveals.append({"group_id": group["group_id"], "witness": fragment["witness"], "position": position})
                    posterior = stratum_posterior(text, visible | revealed, models)
                    remaining = sorted(masked - revealed)
                    remaining_masked += len(remaining)
                    for position in remaining:
                        probabilities = context_distribution(
                            posterior,
                            text,
                            visible | revealed,
                            position,
                            models,
                            global_only=(variant == "ngram_baseline"),
                        )
                        probabilities = [
                            max(1e-12, p) / sum(max(1e-12, q) for q in probabilities)
                            for p in probabilities
                        ]
                        losses.append(-math.log(probabilities[text[position]]))
                    if variant == "ngram_baseline":
                        date_errors.append(abs(mean_date - group["date"]))
                    else:
                        predicted_year = sum(
                            weight * PERIOD_YEARS[stratum // REGIONS]
                            for stratum, weight in enumerate(posterior)
                        )
                        date_errors.append(abs(predicted_year - group["date"]))
            scenario_name = f"{variant}_q{query_budget}"
            scenarios[scenario_name] = {
                "variant": variant,
                "query_budget": query_budget,
                "fragments_evaluated": fragments_evaluated,
                "remaining_masked_characters": remaining_masked,
                "character_log_loss": round(statistics.fmean(losses), 9),
                "date_mae_years": round(statistics.fmean(date_errors), 9),
                "revealed_positions": len(reveals),
                "revealed_sample": reveals[:8],
                "all_reveals_preserved_masked": all(
                    reveal["position"] in set(
                        next(
                            fragment["masked_positions"]
                            for group in corpus["groups_data"]
                            if group["group_id"] == reveal["group_id"]
                            for fragment in group["fragments"]
                            if fragment["witness"] == reveal["witness"]
                        )
                    )
                    for reveal in reveals
                ),
            }
    return {"scenarios": scenarios, "training_mean_date": round(mean_date, 9)}
