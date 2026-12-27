import re
from uuid import uuid4

from .engine import MODEL_ID, MODEL_LICENSE, EngineError, TokenView
from .normalization import original_offsets, normalize
from .resources import (
    FORM_CONCEPTS,
    GRAMMAR,
    RESOURCE_SOURCE,
    RESOURCE_VERSION,
    correction_candidates,
    gloss_for,
    idiom_matches,
    spoken_for,
)


RELATIONS = {
    ("mennä", "Ill", "obl"): ("governs", "The movement verb mennä links to a destination in the illative form."),
    ("odottaa", "Par", "obj"): ("governs", "The verb odottaa requires its object in the partitive form."),
    ("ottaa", "Par", "xcomp"): ("governs", "Ottaa and its partitive complement form the fixed expression ottaa selvää."),
    ("selvä", "Ela", "nmod"): ("governs", "The expression ottaa selvää uses an elative complement for the topic."),
    ("kissa", "Nom", "nummod"): ("governs", "The numeral kaksi requires the following noun in singular partitive form."),
    ("minä", None, "cop:own"): ("governs", "The adessive possessor and olla form the Finnish possession pattern."),
    ("minä", "Nom", "nsubj:cop"): ("governs", "The possession pattern links the adessive possessor to the thing that exists."),
}
NEGATIVE_RELATION = ("governs", "The negative verb determines the connegative form of the main verb.")
AGREEMENT_RELATIONS = {
    ("nsubj", "The subject and finite verb agree in person and number."),
    ("nsubj:cop", "The singular subject and singular predicative agree in this copular clause."),
}


class AnalysisError(Exception):
    def __init__(self, code: str, status: int = 400):
        super().__init__(code)
        self.code = code
        self.status = status


class Analyzer:
    def __init__(self, engine):
        self.engine = engine

    def analyze(self, source_language: str, target_language: str, text: str, nonce=None) -> dict:
        validate(source_language, target_language, text, nonce)
        normalization = normalize(text)
        warnings = []
        try:
            analysis = self.engine.parse(normalization.text)
        except EngineError:
            raise AnalysisError("analysis-unavailable", 503) from None
        if analysis.has_multiword or analysis.has_empty_nodes:
            raise AnalysisError("unsupported-token-alignment", 422)

        tokens = []
        for parsed in analysis.tokens:
            start, end = original_offsets(normalization, parsed.start, parsed.end)
            surface = text[start:end]
            gloss = gloss_for(parsed)
            grammar = GRAMMAR.get(parsed.feats.get("Case")) if gloss is not None else None
            if gloss is not None and parsed.lemma == "ei":
                grammar = "connegative"
            if gloss is not None and parsed.feats.get("Connegative") == "Yes":
                grammar = "connegative"
            spoken = spoken_for(parsed)
            tokens.append(
                {
                    "index": parsed.id - 1,
                    "surface": surface,
                    "start": start,
                    "end": end,
                    "normalizedSurface": parsed.form,
                    "lemma": {
                        "value": parsed.lemma,
                        "status": "reviewed" if gloss is not None else "unverified",
                        "evidence": ["udpipe-1", "reviewed-lexical-entry"] if gloss is not None else ["udpipe-1"],
                    },
                    "pos": {
                        "value": parsed.upos,
                        "status": "unverified",
                        "evidence": ["udpipe-1"],
                    },
                    "features": {
                        "value": parsed.feats,
                        "status": "unverified",
                        "evidence": ["udpipe-1"],
                    },
                    "dependency": {
                        "head": parsed.head - 1 if parsed.head is not None else None,
                        "relation": parsed.deprel,
                        "status": "unverified",
                        "evidence": ["udpipe-1"],
                    },
                    "grammar": {
                        "value": grammar,
                        "status": "reviewed" if grammar is not None else "unavailable",
                        "evidence": ["udpipe-1", "reviewed-grammar-mapping"] if grammar is not None else [],
                    },
                    "form": {
                        "notes": FORM_CONCEPTS.get(grammar, []) if grammar else [],
                        "status": "reviewed" if grammar in FORM_CONCEPTS else "unavailable",
                        "conceptIds": [f"fi-{grammar}"] if grammar else [],
                    },
                    "gloss": {
                        "value": gloss,
                        "status": "reviewed" if gloss is not None else "unavailable",
                        "resourceId": f"{RESOURCE_VERSION}:{parsed.lemma}" if gloss is not None else None,
                    },
                    "spoken": spoken_value(spoken, parsed),
                }
            )

        relations = build_relations(tokens)
        engine_tokens = [TokenView.from_result(token) for token in tokens]
        matched_idioms = idiom_matches(engine_tokens)
        for idiom in matched_idioms:
            override = idiom.pop("gloss", None)
            if override is not None:
                for token in tokens:
                    if token["lemma"]["value"] == override["lemma"]:
                        token["gloss"] = {
                            "value": override["value"],
                            "status": "reviewed",
                            "resourceId": f"{RESOURCE_VERSION}:{idiom['id']}",
                        }
        idioms = [
            {key: value for key, value in item.items() if key not in {"lemmas", "forms", "allowFollowing"}}
            for item in matched_idioms
        ]
        examples = [example for idiom in idioms for example in idiom.pop("examples")]
        corrections = correction_candidates(text, engine_tokens)
        released_corrections = []
        if corrections:
            warnings.append("correction-unverified-independent-evidence")
        correction_status = "unavailable"
        normalization_status = normalization.as_dict()
        return {
            "schemaVersion": "1.0.0-spike",
            "requestId": str(uuid4()),
            "sourceLanguage": source_language,
            "targetLanguage": target_language,
            "text": text,
            "status": "partial",
            "normalization": normalization_status,
            "tokens": tokens,
            "relations": relations,
            "idioms": idioms,
            "corrections": released_corrections,
            "examples": examples,
            "translation": {"value": None, "status": "unavailable", "reason": "no-translation-component"},
            "fieldStatus": {
                "analysis": "unverified",
                "relations": "reviewed" if relations else "unavailable",
                "idioms": "reviewed" if idioms else "unavailable",
                "corrections": correction_status,
                "translation": "unavailable",
            },
            "warnings": warnings,
            "resources": {
                "model": MODEL_ID,
                "modelLicense": MODEL_LICENSE,
                "reviewed": RESOURCE_VERSION,
                "reviewedSource": RESOURCE_SOURCE,
                "engine": "udpipe-1",
            },
        }


def spoken_value(spoken, parsed):
    if spoken is None:
        return {"form": None, "notes": [], "status": "unavailable"}
    form, notes = spoken
    if form == parsed.form:
        return {"form": None, "notes": [], "status": "not-needed"}
    return {"form": form, "notes": notes, "status": "reviewed", "resourceId": RESOURCE_VERSION}


def build_relations(tokens):
    results = []
    for token in tokens:
        dependency = token["dependency"]
        head = dependency["head"]
        if head is None or not 0 <= head < len(tokens):
            continue
        governor = tokens[head]
        key = (
            governor["lemma"]["value"],
            token["features"]["value"].get("Case"),
            dependency["relation"],
        )
        rule = RELATIONS.get(key)
        if governor["lemma"]["value"] == "ei" and dependency["relation"] in {"conj", "ccomp", "xcomp", "advcl"}:
            rule = NEGATIVE_RELATION
        if token["lemma"]["value"] == "ei" and token["features"]["value"].get("Connegative") != "Yes":
            if governor["features"]["value"].get("Connegative") == "Yes":
                rule = NEGATIVE_RELATION
        if rule is None and dependency["relation"] in AGREEMENT_RELATIONS:
            if governor["pos"]["value"] in {"VERB", "AUX", "ADJ", "NOUN"}:
                governor_features = governor["features"]["value"]
                token_features = token["features"]["value"]
                if (
                    governor_features.get("Number") is not None
                    and governor_features.get("Number") == token_features.get("Number")
                    and governor_features.get("Person") == token_features.get("Person")
                ):
                    rule = ("agrees", AGREEMENT_RELATIONS[dependency["relation"]])
        if rule is None:
            continue
        direction, explanation = rule
        pair = {governor["index"], token["index"]}
        if any(set(item["tokens"]) == pair for item in results):
            continue
        results.append(
            {
                "tokens": sorted(pair),
                "direction": direction,
                "governor": governor["index"],
                "dependent": token["index"],
                "conceptId": f"fi-{governor['lemma']['value']}-{dependency['relation']}",
                "explanation": {"text": explanation, "min": "beginner"},
                "status": "reviewed",
                "evidence": ["udpipe-1", "reviewed-relation-mapping"],
            }
        )
    return results


def validate(source_language, target_language, text, nonce):
    if source_language != "fi":
        raise AnalysisError("unsupported-source-language", 422)
    if target_language != "en":
        raise AnalysisError("unsupported-target-language", 422)
    if not isinstance(text, str) or not text.strip():
        raise AnalysisError("empty-text", 422)
    if len(text) > 500 or len(text.encode("utf-8")) > 2000:
        raise AnalysisError("text-too-long", 413)
    if len(re.findall(r"\S+", text)) > 64:
        raise AnalysisError("too-many-tokens", 413)
    if text.count("\n") > 0:
        raise AnalysisError("multiple-lines-unsupported", 422)
    if nonce is not None and (not isinstance(nonce, str) or len(nonce) > 64):
        raise AnalysisError("invalid-nonce", 422)
