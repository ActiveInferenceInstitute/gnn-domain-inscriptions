import math
import unittest

from inscription_study.core import (
    DEV_GROUPS,
    GROUPS,
    MASKED_POSITIONS,
    QUERY_BUDGETS,
    STRATA,
    STRIDES,
    TEXT_LENGTH,
    WITNESSES_PER_GROUP,
    choose_entropy_reveal,
    context_distribution,
    entropy_bits,
    evaluate_restoration,
    fit_models,
    make_corpus,
    stratum_posterior,
    training_mean_date,
)


class InscriptionCoreTests(unittest.TestCase):
    def test_corpus_pinned_group_split_and_witnesses(self):
        first = make_corpus()
        second = make_corpus()
        self.assertEqual(first, second)
        groups = first["groups_data"]
        self.assertEqual(len(groups), GROUPS)
        self.assertEqual(len([g for g in groups if g["split"] == "development"]), DEV_GROUPS)
        self.assertEqual(len([g for g in groups if g["split"] == "held_out"]), GROUPS - DEV_GROUPS)
        self.assertTrue(
            {g["group_id"] for g in groups if g["split"] == "development"}.isdisjoint(
                {g["group_id"] for g in groups if g["split"] == "held_out"}
            )
        )
        for group in groups:
            self.assertEqual(len(group["fragments"]), WITNESSES_PER_GROUP)
            self.assertEqual(group["stride"], STRIDES[(group["period"], group["region"])])
            for witness, fragment in enumerate(group["fragments"]):
                self.assertEqual(fragment["witness"], witness)
                self.assertEqual(len(fragment["text"]), TEXT_LENGTH)
                self.assertEqual(len(fragment["masked_positions"]), MASKED_POSITIONS)
                self.assertEqual(len(set(fragment["masked_positions"])), MASKED_POSITIONS)
                self.assertEqual(fragment["mask_source"], "preserved_character")
                self.assertTrue(all(0 <= pos < TEXT_LENGTH for pos in fragment["masked_positions"]))

    def test_model_estimation_recovers_strides(self):
        corpus = make_corpus()
        models = fit_models(corpus)
        self.assertEqual(len(models["stratum_transitions"]), STRATA)
        self.assertGreater(models["visible_transition_pairs"], 0)
        for stratum, probabilities in enumerate(models["stratum_transitions"]):
            for row in probabilities:
                self.assertAlmostEqual(sum(row), 1.0, places=12)
                self.assertTrue(all(value > 0 for value in row))
        estimated_strides = []
        for stratum, probabilities in enumerate(models["stratum_transitions"]):
            best_step = max(
                range(1, 10),
                key=lambda step: sum(probabilities[symbol][(symbol + step) % 10] for symbol in range(10)),
            )
            estimated_strides.append(best_step)
        self.assertEqual(estimated_strides, [stride for (_, _), stride in sorted(STRIDES.items())])
        for row in models["global_transitions"]:
            self.assertAlmostEqual(sum(row), 1.0, places=12)

    def test_posterior_and_context_distribution(self):
        corpus = make_corpus()
        models = fit_models(corpus)
        held_group = next(group for group in corpus["groups_data"] if group["split"] == "held_out")
        fragment = held_group["fragments"][0]
        masked = set(fragment["masked_positions"])
        visible = set(range(TEXT_LENGTH)) - masked
        posterior = stratum_posterior(fragment["text"], visible, models)
        self.assertAlmostEqual(sum(posterior), 1.0, places=9)
        self.assertEqual(max(range(STRATA), key=lambda s: posterior[s]), held_group["stratum"])
        position = fragment["masked_positions"][0]
        probs = context_distribution(posterior, fragment["text"], visible, position, models)
        self.assertAlmostEqual(sum(probs), 1.0, places=9)
        global_probs = context_distribution(
            posterior, fragment["text"], visible, position, models, global_only=True
        )
        self.assertAlmostEqual(sum(global_probs), 1.0, places=9)
        self.assertEqual(len(probs), 10)
        self.assertEqual(len(global_probs), 10)
        self.assertTrue(math.isfinite(entropy_bits(probs)))

    def test_entropy_reveal_choice_and_preserved_masks(self):
        corpus = make_corpus()
        models = fit_models(corpus)
        held_group = next(group for group in corpus["groups_data"] if group["split"] == "held_out")
        fragment = held_group["fragments"][0]
        text = fragment["text"]
        masked = set(fragment["masked_positions"])
        visible = set(range(TEXT_LENGTH)) - masked
        posterior = stratum_posterior(text, visible, models)
        revealed = set()
        for _ in range(3):
            position = choose_entropy_reveal(posterior, text, visible, masked, revealed, models)
            self.assertIn(position, masked)
            self.assertNotIn(position, revealed)
            revealed.add(position)
        self.assertEqual(len(revealed), 3)
        self.assertTrue(revealed.issubset(masked))

    def test_restoration_metrics_order_and_determinism(self):
        corpus = make_corpus()
        models = fit_models(corpus)
        evaluation = evaluate_restoration(corpus, models)
        scenarios = evaluation["scenarios"]
        ngram = scenarios["ngram_baseline_q0"]
        contextual = scenarios["contextual_restorer_q0"]
        self.assertLess(contextual["character_log_loss"], ngram["character_log_loss"])
        self.assertLess(contextual["date_mae_years"], ngram["date_mae_years"])
        losses = [scenarios[f"contextual_restorer_q{budget}"]["character_log_loss"] for budget in QUERY_BUDGETS]
        self.assertTrue(all(b < a for a, b in zip(losses, losses[1:])))
        self.assertEqual(evaluation["training_mean_date"], round(training_mean_date(corpus), 9))
        self.assertEqual(evaluation, evaluate_restoration(corpus, models))
        held_fragments = sum(1 for group in corpus["groups_data"] if group["split"] == "held_out" for _ in group["fragments"])
        self.assertEqual(scenarios["contextual_restorer_q3"]["revealed_positions"], held_fragments * 3)


if __name__ == "__main__":
    unittest.main()
