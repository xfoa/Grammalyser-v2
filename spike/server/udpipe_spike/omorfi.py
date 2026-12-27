from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class MorphologyAnalysis:
    lemmas: tuple[str, ...]
    upos: str
    features: dict[str, str]
    guessed: bool


class OmorfiAdapter:
    def __init__(self, model_path: str):
        try:
            from omorfi import Omorfi
        except ImportError as error:
            raise RuntimeError("omorfi-unavailable") from error
        self._omorfi = Omorfi()
        self._omorfi.load_analyser(model_path)
        self._lock = Lock()

    def analyze(self, surface: str) -> list[MorphologyAnalysis]:
        with self._lock:
            analyses = self._omorfi.analyse(surface)
            results = [
                MorphologyAnalysis(
                    tuple(analysis.get_lemmas()),
                    analysis.get_upos(),
                    dict(analysis.get_ufeats()),
                    "[GUESS=" in analysis.raw,
                )
                for analysis in analyses
            ]
        if results and all(item.guessed for item in results):
            return []
        return [item for item in results if not item.guessed]


def compare_token(surface: str, lemma: str, upos: str, features: dict[str, str], analyses) -> dict:
    recognized = bool(analyses)
    lemma_analyses = [item for item in analyses if lemma in item.lemmas]
    upos_analyses = [item for item in lemma_analyses if item.upos == upos]
    supported_features = set(features).intersection(*(set(item.features) for item in analyses)) if analyses else set()
    feature_analyses = [
        item
        for item in upos_analyses
        if all(item.features.get(key) == value for key, value in features.items() if key in supported_features)
    ]
    return {
        "recognized": recognized,
        "analysisCount": len(analyses),
        "lemmaAgrees": bool(lemma_analyses),
        "uposAgrees": bool(upos_analyses),
        "featuresAgree": bool(feature_analyses),
        "lemmaCandidates": sorted({lemma for item in analyses for lemma in item.lemmas}),
        "uposCandidates": sorted({item.upos for item in analyses}),
        "ambiguous": len({(item.lemmas, item.upos, tuple(sorted(item.features.items()))) for item in analyses}) > 1,
    }
