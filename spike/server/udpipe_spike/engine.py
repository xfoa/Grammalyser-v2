from dataclasses import dataclass
from threading import Lock


MODEL_ID = "finnish-tdt-ud-2.5-191206"
MODEL_LICENSE = "CC-BY-NC-SA-4.0"


class EngineError(Exception):
    pass


@dataclass(frozen=True)
class TokenView:
    id: int
    form: str
    lemma: str
    upos: str
    feats: dict[str, str]
    head: int | None
    deprel: str

    @classmethod
    def from_result(cls, token):
        return cls(
            token["index"] + 1,
            token["normalizedSurface"],
            token["lemma"]["value"],
            token["pos"]["value"],
            token["features"]["value"],
            token["dependency"]["head"],
            token["dependency"]["relation"],
        )


@dataclass(frozen=True)
class ParsedToken:
    id: int
    form: str
    lemma: str
    upos: str
    feats: dict[str, str]
    head: int | None
    deprel: str
    start: int
    end: int


@dataclass(frozen=True)
class ParsedAnalysis:
    tokens: list[ParsedToken]
    has_multiword: bool = False
    has_empty_nodes: bool = False


def parse_features(value: str) -> dict[str, str]:
    if value == "_":
        return {}
    result = {}
    for item in value.split("|"):
        key, separator, feature = item.partition("=")
        if not separator:
            raise EngineError("invalid-features")
        result[key] = feature
    return result


def parse_conllu(conllu: str, text: str) -> ParsedAnalysis:
    tokens = []
    has_multiword = False
    has_empty_nodes = False
    cursor = 0
    sentence_offset = 0
    for line in conllu.splitlines() + [""]:
        if not line:
            sentence_offset = len(tokens)
            continue
        if line.startswith("#"):
            continue
        columns = line.split("\t")
        if len(columns) != 10:
            raise EngineError("invalid-conllu")
        token_id = columns[0]
        if "-" in token_id:
            has_multiword = True
            continue
        if "." in token_id:
            has_empty_nodes = True
            continue
        try:
            int(token_id)
            raw_head = int(columns[6])
        except ValueError as error:
            raise EngineError("invalid-token-index") from error
        form = columns[1]
        start = text.find(form, cursor)
        if start < 0:
            raise EngineError("token-offset-mismatch")
        end = start + len(form)
        cursor = end
        head = raw_head + sentence_offset if raw_head else None
        tokens.append(
            ParsedToken(
                len(tokens) + 1,
                form,
                columns[2],
                columns[3],
                parse_features(columns[5]),
                head,
                columns[7],
                start,
                end,
            )
        )
    if not tokens:
        raise EngineError("empty-analysis")
    if any(token.head is not None and not 0 < token.head <= len(tokens) for token in tokens):
        raise EngineError("invalid-head")
    return ParsedAnalysis(tokens, has_multiword, has_empty_nodes)


class UDPipeEngine:
    def __init__(self, model_path: str):
        try:
            import ufal.udpipe as udpipe
        except ImportError as error:
            raise EngineError("udpipe-binding-unavailable") from error
        self._udpipe = udpipe
        self._lock = Lock()
        model = udpipe.Model.load(model_path)
        if model is None:
            raise EngineError("model-load-failed")
        self._model = model
        self._pipeline = udpipe.Pipeline(
            model,
            "tokenize",
            udpipe.Pipeline.DEFAULT,
            udpipe.Pipeline.DEFAULT,
            "conllu",
        )

    def parse(self, text: str) -> ParsedAnalysis:
        with self._lock:
            error = self._udpipe.ProcessingError()
            output = self._pipeline.process(text, error)
            if error.occurred():
                raise EngineError("udpipe-processing-failed")
            return parse_conllu(output, text)
