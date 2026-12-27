import io
import json
import logging
import unittest
from udpipe_spike.omorfi import MorphologyAnalysis, compare_token
from unittest.mock import patch

from udpipe_spike.analysis import AnalysisError, Analyzer, validate
from udpipe_spike.engine import EngineError, ParsedAnalysis, ParsedToken, parse_conllu
from udpipe_spike.normalization import normalize, original_offsets
from udpipe_spike.server import AnalysisHandler


CONLLU = """# sent_id = 1
1\tKissa\tkissa\tNOUN\tN\tCase=Nom|Number=Sing\t2\tnsubj\t_\t_
2\tnukkuu\tnukkua\tVERB\tV\tNumber=Sing|Person=3\t0\troot\t_\tSpaceAfter=No
3\t.\t.\tPUNCT\tPunct\t_\t2\tpunct\t_\t_
"""


CONTROL_CONLLU = """1\tOlen\tolla\tAUX\tV\tNumber=Sing|Person=1\t0\troot\t_\t_
2\tkaupassa\tkauppa\tNOUN\tN\tCase=Ine|Number=Sing\t1\tobl\t_\tSpaceAfter=No
3\t.\t.\tPUNCT\tPunct\t_\t1\tpunct\t_\t_
"""


class FakeEngine:
    def parse(self, text):
        if text == "Minä menen kaupassa.":
            return ParsedAnalysis([
                ParsedToken(1, "Minä", "minä", "PRON", {"Case": "Nom"}, 2, "nsubj", 0, 4),
                ParsedToken(2, "menen", "mennä", "VERB", {"Number": "Sing", "Person": "1"}, None, "root", 5, 10),
                ParsedToken(3, "kaupassa", "kauppa", "NOUN", {"Case": "Ine"}, 2, "obl", 11, 19),
                ParsedToken(4, ".", ".", "PUNCT", {}, 2, "punct", 19, 20),
            ])
        if text == "Minä menen kauppaan.":
            return ParsedAnalysis([
                ParsedToken(1, "Minä", "minä", "PRON", {"Case": "Nom"}, 2, "nsubj", 0, 4),
                ParsedToken(2, "menen", "mennä", "VERB", {"Number": "Sing", "Person": "1"}, None, "root", 5, 10),
                ParsedToken(3, "kauppaan", "kauppa", "NOUN", {"Case": "Ill"}, 2, "obl", 11, 19),
                ParsedToken(4, ".", ".", "PUNCT", {}, 2, "punct", 19, 20),
            ])
        if text == "Olen kaupassa.":
            return parse_conllu(CONTROL_CONLLU, text)
        return parse_conllu(CONLLU, text)


class FailingEngine:
    def parse(self, text):
        raise EngineError("test-failure")


class OffsetTests(unittest.TestCase):
    def test_conllu_offsets_include_punctuation(self):
        result = parse_conllu(CONLLU, "Kissa nukkuu.")
        self.assertEqual([(item.form, item.start, item.end) for item in result.tokens], [("Kissa", 0, 5), ("nukkuu", 6, 12), (".", 12, 13)])
        self.assertEqual(result.tokens[0].head, 2)

    def test_mismatched_model_token_fails(self):
        with self.assertRaisesRegex(EngineError, "token-offset-mismatch"):
            parse_conllu(CONLLU, "Koira nukkuu.")

    def test_normalization_preserves_all_original_offsets(self):
        text = "Mä meen kauppaan, mutta en osta mitään."
        result = normalize(text)
        self.assertEqual(result.text, "Minä menen kauppaan, mutta en osta mitään.")
        normalized_start = result.text.index("kauppaan")
        start, end = original_offsets(result, normalized_start, normalized_start + len("kauppaan"))
        self.assertEqual(text[start:end], "kauppaan")
        normalized_start = result.text.index("mutta")
        start, end = original_offsets(result, normalized_start, normalized_start + len("mutta"))
        self.assertEqual(text[start:end], "mutta")
        self.assertEqual(len(result.mappings), 2)

    def test_uppercase_and_decomposed_unicode_preserve_offsets(self):
        text = "MÄ MEEN HÄMEENLINNAAN! Cafe\u0301 näkyy."
        result = normalize(text)
        self.assertEqual(result.text, "MINÄ MENEN HÄMEENLINNAAN! Cafe\u0301 näkyy.")
        normalized_forms = ["MINÄ", "MENEN", "HÄMEENLINNAAN", "!", "Cafe\u0301", "näkyy", "."]
        cursor = 0
        for form in normalized_forms:
            start = result.text.index(form, cursor)
            end = start + len(form)
            original_start, original_end = original_offsets(result, start, end)
            self.assertEqual(text[original_start:original_end], {"MINÄ": "MÄ", "MENEN": "MEEN"}.get(form, form))
            cursor = end


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.result = Analyzer(FakeEngine()).analyze("fi", "en", "Kissa nukkuu.")

    def test_normalized_schema_contains_no_probability_scores(self):
        serialized = json.dumps(self.result)
        self.assertNotIn("probability", serialized)
        self.assertNotIn("score", serialized)
        self.assertEqual(self.result["resources"]["engine"], "udpipe-1")
        self.assertEqual(self.result["resources"]["modelLicense"], "CC-BY-NC-SA-4.0")
        self.assertEqual(self.result["status"], "partial")

    def test_unsupported_gloss_and_translation_are_unavailable(self):
        self.assertIsNone(self.result["translation"]["value"])
        self.assertEqual(self.result["translation"]["status"], "unavailable")
        self.assertIsNone(self.result["tokens"][-1]["gloss"]["value"])
        self.assertEqual(self.result["tokens"][-1]["gloss"]["status"], "unavailable")

    def test_correction_abstains_without_independent_evidence(self):
        result = Analyzer(FakeEngine()).analyze("fi", "en", "Minä menen kaupassa.")
        self.assertEqual(result["corrections"], [])
        self.assertEqual(result["fieldStatus"]["corrections"], "unavailable")
        self.assertIn("correction-unverified-independent-evidence", result["warnings"])
        result = Analyzer(FakeEngine()).analyze("fi", "en", "Olen kaupassa.")
        self.assertEqual(result["corrections"], [])
        self.assertNotIn("correction-unverified-independent-evidence", result["warnings"])

    def test_parser_failure_does_not_expose_content(self):
        with self.assertRaises(AnalysisError) as error:
            Analyzer(FailingEngine()).analyze("fi", "en", "Kissa nukkuu.")
        self.assertEqual(error.exception.code, "analysis-unavailable")
        self.assertEqual(error.exception.status, 503)

    def test_request_limits_and_languages(self):
        for args in [("sv", "en", "Kissa"), ("fi", "sv", "Kissa")]:
            with self.assertRaises(AnalysisError):
                validate(*args, None)
        with self.assertRaises(AnalysisError):
            validate("fi", "en", "x" * 501, None)
        with self.assertRaises(AnalysisError):
            validate("fi", "en", "Kissa\nNukkuu", None)
        with self.assertRaises(AnalysisError) as error:
            validate("fi", "en", " ".join(["sana"] * 65), None)
        self.assertEqual(error.exception.code, "too-many-tokens")


class MorphologyTests(unittest.TestCase):
    def test_kaupassa_parser_error_disagrees_with_independent_analysis(self):
        analyses = [MorphologyAnalysis(("kauppa",), "NOUN", {"Case": "Ine", "Number": "Sing"}, False)]
        comparison = compare_token("kaupassa", "kaupassa", "NOUN", {"Case": "Ine", "Number": "Sing"}, analyses)
        self.assertTrue(comparison["recognized"])
        self.assertFalse(comparison["lemmaAgrees"])
        self.assertEqual(comparison["lemmaCandidates"], ["kauppa"])

    def test_ambiguous_readings_preserve_agreement_without_disambiguation(self):
        analyses = [
            MorphologyAnalysis(("kauppa",), "NOUN", {"Case": "Ill", "Number": "Sing"}, False),
            MorphologyAnalysis(("kaupata",), "VERB", {"Number": "Sing", "Person": "1"}, False),
        ]
        comparison = compare_token("kauppaan", "kauppa", "NOUN", {"Case": "Ill", "Number": "Sing"}, analyses)
        self.assertTrue(comparison["ambiguous"])
        self.assertTrue(comparison["lemmaAgrees"])
        self.assertTrue(comparison["featuresAgree"])


class PrivacyTests(unittest.TestCase):
    def test_access_log_does_not_emit_a_sentence_canary(self):
        stream = io.StringIO()
        request_handler = object.__new__(AnalysisHandler)
        with patch("sys.stderr", stream):
            request_handler.log_message("%s", "Kissa nukkuu.")
        self.assertEqual(stream.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
