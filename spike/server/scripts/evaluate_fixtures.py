import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import statistics
import time

from udpipe_spike.analysis import AnalysisError, Analyzer
from udpipe_spike.engine import UDPipeEngine
from udpipe_spike.omorfi import OmorfiAdapter, compare_token


def compare(gold, result):
    actual = result["tokens"]
    forms_match = [token["surface"] for token in actual] == [token["form"] for token in gold["tokens"]]
    failures = []
    counts = Counter()
    eligible = Counter()
    for index, expected in enumerate(gold["tokens"]):
        if index >= len(actual):
            failures.append({"token": index + 1, "field": "missing"})
            continue
        token = actual[index]
        checks = {
            "lemma": token["lemma"]["value"] == expected["lemma"],
            "upos": token["pos"]["value"] == expected["upos"],
            "ufeats": all(token["features"]["value"].get(key) == value for key, value in expected["feats"].items()),
            "uas": (token["dependency"]["head"] + 1 if token["dependency"]["head"] is not None else 0) == expected["head"],
            "las": (token["dependency"]["head"] + 1 if token["dependency"]["head"] is not None else 0) == expected["head"] and token["dependency"]["relation"].split(":")[0] == expected["deprel"].split(":")[0],
        }
        for field, correct in checks.items():
            eligible[field] += 1
            if correct:
                counts[field] += 1
            else:
                failures.append({"token": index + 1, "form": expected["form"], "field": field, "expected": expected.get(field, expected.get("feats") if field == "ufeats" else expected.get("head") if field == "uas" else expected.get("deprel") if field == "las" else None), "actual": token["lemma"]["value"] if field == "lemma" else token["pos"]["value"] if field == "upos" else token["features"]["value"] if field == "ufeats" else token["dependency"]})
    return forms_match, eligible, counts, failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--omorfi-model")
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    fixtures = json.loads((Path(__file__).parents[1] / "fixtures" / "fi.json").read_text())
    reviewed = json.loads((Path(__file__).parents[1] / "fixtures" / "fi-reviewed.json").read_text())
    analyzer = Analyzer(UDPipeEngine(arguments.model))
    omorfi = OmorfiAdapter(arguments.omorfi_model) if arguments.omorfi_model else None
    all_cases = fixtures["curated"] + fixtures["freeForm"]
    case_results = []
    coverage = Counter()
    total_tokens = 0
    for case in all_cases:
        result = analyzer.analyze("fi", "en", case["text"])
        total_tokens += len(result["tokens"])
        coverage["reviewedLemmas"] += sum(token["lemma"]["status"] == "reviewed" for token in result["tokens"])
        coverage["reviewedGlosses"] += sum(token["gloss"]["status"] == "reviewed" for token in result["tokens"])
        coverage["releasedCorrections"] += len(result["corrections"])
        offset_ok = all(token["surface"] == case["text"][token["start"]:token["end"]] for token in result["tokens"])
        case_results.append({"id": case["id"], "category": case.get("category", "curated-product"), "tokenCount": len(result["tokens"]), "offsetIntegrity": offset_ok, "correctionCount": len(result["corrections"]), "glossCount": sum(token["gloss"]["status"] == "reviewed" for token in result["tokens"])})
    eligible = Counter()
    correct = Counter()
    diagnostic_results = []
    agreement = Counter()
    morphology_failures = []
    morphology_latencies = []
    for case in reviewed["cases"]:
        result = analyzer.analyze("fi", "en", case["text"])
        forms_match, case_eligible, case_correct, failures = compare(case, result)
        failures = [{"formSha256": hashlib.sha256(failure.pop("form").encode()).hexdigest()[:12], **failure} if "form" in failure else failure for failure in failures]
        eligible.update(case_eligible)
        correct.update(case_correct)
        morphology = []
        for index, token in enumerate(result["tokens"]):
            if token["pos"]["value"] == "PUNCT" or omorfi is None:
                continue
            started = time.perf_counter_ns()
            analyses = omorfi.analyze(token["normalizedSurface"][:1].lower() + token["normalizedSurface"][1:])
            morphology_latencies.append((time.perf_counter_ns() - started) / 1_000_000)
            comparison = compare_token(token["normalizedSurface"], token["lemma"]["value"], token["pos"]["value"], token["features"]["value"], analyses)
            agreement["eligible"] += 1
            for field in ("recognized", "lemmaAgrees", "uposAgrees", "featuresAgree", "ambiguous"):
                if comparison[field]:
                    agreement[field] += 1
            expected = case["tokens"][index]
            if not comparison["lemmaAgrees"]:
                morphology_failures.append({"caseId": case["id"], "token": index + 1, "formSha256": hashlib.sha256(token["surface"].encode()).hexdigest()[:12], "udpipeLemma": token["lemma"]["value"], "goldLemma": expected["lemma"], "omorfiCandidates": comparison["lemmaCandidates"]})
            morphology.append({"token": index + 1, **comparison})
        diagnostic_results.append({"id": case["id"], "formsMatch": forms_match, "failures": failures, "morphology": morphology})
    output = {
        "fixtureVersion": fixtures["version"],
        "reviewStatus": reviewed["status"],
        "productCases": len(all_cases),
        "productTokens": total_tokens,
        "productCoverage": {**coverage, "reviewedLemmaPercent": round(coverage["reviewedLemmas"] / total_tokens * 100, 2), "reviewedGlossPercent": round(coverage["reviewedGlosses"] / total_tokens * 100, 2)},
        "productCaseResults": case_results,
        "diagnosticCases": len(reviewed["cases"]),
        "diagnosticMetrics": {field: {"correct": correct[field], "total": eligible[field], "percent": round(correct[field] / eligible[field] * 100, 2)} for field in ("lemma", "upos", "ufeats", "uas", "las")},
        "diagnosticResults": diagnostic_results,
        "omorfi": {"available": omorfi is not None, "agreement": agreement, "lemmaDisagreements": morphology_failures, "meanLookupMs": None if not morphology_latencies else round(statistics.fmean(morphology_latencies), 4)},
    }
    Path(arguments.output).write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if key not in {"productCaseResults", "diagnosticResults"}}, indent=2))


if __name__ == "__main__":
    main()
