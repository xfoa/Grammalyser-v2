import json
import os
from pathlib import Path
import unittest

from udpipe_spike.analysis import Analyzer
from udpipe_spike.engine import UDPipeEngine


MODEL_PATH = os.environ.get("UDPIPE_MODEL_PATH")
FIXTURES = json.loads((Path(__file__).parents[1] / "fixtures" / "fi.json").read_text())


@unittest.skipUnless(MODEL_PATH, "Set UDPIPE_MODEL_PATH for real UDPipe 1 model tests.")
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = Analyzer(UDPipeEngine(MODEL_PATH))

    def analyze(self, fixture):
        return self.analyzer.analyze("fi", "en", fixture["text"])

    def test_curated_lemmas_and_offsets(self):
        expected_error = {
            "id": "shop-error",
            "actual": ["minä", "mennä", "kaupassa", "."],
            "expected": ["minä", "mennä", "kauppa", "."],
        }
        mismatches = []
        for fixture in FIXTURES["curated"]:
            result = self.analyze(fixture)
            self.assertTrue(all(token["surface"] == fixture["text"][token["start"]:token["end"]] for token in result["tokens"]))
            actual = [token["lemma"]["value"] for token in result["tokens"]]
            if actual != fixture["lemmas"]:
                mismatches.append({"id": fixture["id"], "actual": actual, "expected": fixture["lemmas"]})
        self.assertEqual(mismatches, [expected_error])

    def test_curated_enrichment_and_correction_abstention(self):
        results = {item["id"]: self.analyze(item) for item in FIXTURES["curated"]}
        self.assertEqual(results["find-out"]["idioms"][0]["id"], "ottaa-selvaa")
        self.assertEqual(results["in-a-hurry"]["idioms"][0]["id"], "adessive-olla-kiire")
        self.assertEqual(results["spoken-shopping"]["normalization"]["text"], "Minä menen kauppaan.")
        self.assertEqual(results["shop-error"]["corrections"], [])
        self.assertEqual(results["agreement-error"]["corrections"], [])
        self.assertTrue(all(result["fieldStatus"]["corrections"] == "unavailable" for result in results.values()))
        self.assertTrue(results["dont-understand"]["relations"])

    def test_kaupassa_parser_lemma_regressions(self):
        observed = {}
        for text in ["Minä menen kaupassa.", "Olen kaupassa.", "Kaupassa on hiljaista."]:
            result = self.analyzer.analyze("fi", "en", text)
            token = next(token for token in result["tokens"] if token["surface"].casefold() == "kaupassa")
            observed[text] = token["lemma"]["value"]
        self.assertEqual(observed, {"Minä menen kaupassa.": "kaupassa", "Olen kaupassa.": "kaupa", "Kaupassa on hiljaista.": "Kaupa"})

    def test_free_form_offsets_and_abstention(self):
        for fixture in FIXTURES["freeForm"]:
            result = self.analyze(fixture)
            self.assertTrue(all(token["surface"] == fixture["text"][token["start"]:token["end"]] for token in result["tokens"]))
            if "expectedTokens" in fixture:
                self.assertEqual([token["surface"] for token in result["tokens"]], fixture["expectedTokens"])
            if "standard" in fixture:
                self.assertEqual(result["normalization"]["text"], fixture["standard"])
            if fixture.get("expectedUnavailableGlosses"):
                self.assertTrue(all(token["gloss"]["value"] is None for token in result["tokens"]))
            if "expectedCorrectionCount" in fixture:
                self.assertEqual(len(result["corrections"]), fixture["expectedCorrectionCount"])


if __name__ == "__main__":
    unittest.main()
