import json
import tempfile
import unittest
from pathlib import Path

from inscription_study import study
from inscription_study.core import GROUPS, QUERY_BUDGETS, WITNESSES_PER_GROUP


class InscriptionStudyTests(unittest.TestCase):
    def test_protocol_declares_synthetic_corpus_and_authentic_loss_boundary(self):
        protocol = study.collect_protocol()
        self.assertEqual(protocol["pinned_corpus"]["groups"], GROUPS)
        self.assertEqual(protocol["pinned_corpus"]["witnesses_per_group"], WITNESSES_PER_GROUP)
        self.assertEqual(protocol["pinned_corpus"]["query_budgets"], list(QUERY_BUDGETS))
        self.assertIn("Ithaca", protocol["pinned_corpus"]["ithaca_note"])
        self.assertIn("authentic losses", " ".join(protocol["limitations"]))
        self.assertIn("No remote", protocol["release_boundary"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            corpus = json.loads((target / "corpus-data.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertTrue(gate["group_split_disjoint"])
            self.assertTrue(gate["related_witnesses_same_split"])
            self.assertTrue(gate["preserved_characters_evaluable"])
            self.assertTrue(gate["query_outcomes_evaluable"])
            self.assertTrue(gate["contextual_beats_ngram"])
            self.assertTrue(gate["entropy_reveals_reduce_log_loss"])
            self.assertEqual(len(corpus["groups_data"]), GROUPS)
            self.assertEqual(
                analysis["restoration_scenarios"]["contextual_restorer_q3"]["revealed_positions"],
                8 * WITNESSES_PER_GROUP * 3,
            )
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
