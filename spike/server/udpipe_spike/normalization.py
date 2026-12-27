from dataclasses import dataclass
import re


RESOURCE_VERSION = "fi-static-0.1.0"
WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
PAIRS = {
    "mä": "minä",
    "meen": "menen",
    "mulla": "minulla",
    "oon": "olen",
}


@dataclass(frozen=True)
class Mapping:
    original_start: int
    original_end: int
    normalized_start: int
    normalized_end: int
    source: str
    target: str


@dataclass(frozen=True)
class Normalization:
    original: str
    text: str
    mappings: tuple[Mapping, ...]

    def as_dict(self) -> dict:
        status = "available" if self.mappings else "not-needed"
        return {
            "status": status,
            "text": self.text if self.mappings else None,
            "resourceId": RESOURCE_VERSION,
            "mappings": [
                {
                    "originalStart": item.original_start,
                    "originalEnd": item.original_end,
                    "normalizedStart": item.normalized_start,
                    "normalizedEnd": item.normalized_end,
                    "source": item.source,
                    "target": item.target,
                }
                for item in self.mappings
            ],
        }


def preserve_case(source: str, target: str) -> str:
    if source.isupper():
        return target.upper()
    if source[:1].isupper():
        return target[:1].upper() + target[1:]
    return target


def normalize(text: str) -> Normalization:
    parts = []
    mappings = []
    cursor = 0
    normalized_length = 0
    for match in WORD_RE.finditer(text):
        source = match.group(0)
        target = PAIRS.get(source.casefold())
        if target is None:
            continue
        unchanged = text[cursor:match.start()]
        parts.append(unchanged)
        normalized_length += len(unchanged)
        replacement = preserve_case(source, target)
        mapping = Mapping(
            match.start(),
            match.end(),
            normalized_length,
            normalized_length + len(replacement),
            source,
            replacement,
        )
        mappings.append(mapping)
        parts.append(replacement)
        normalized_length += len(replacement)
        cursor = match.end()
    parts.append(text[cursor:])
    normalized = "".join(parts) if mappings else text
    return Normalization(text, normalized, tuple(mappings))


def original_offsets(normalization: Normalization, start: int, end: int) -> tuple[int, int]:
    containing = [
        item
        for item in normalization.mappings
        if item.normalized_start <= start and end <= item.normalized_end
    ]
    if containing:
        item = containing[0]
        if start != item.normalized_start or end != item.normalized_end:
            raise ValueError("changed-token-alignment")
        return item.original_start, item.original_end

    previous = None
    for item in normalization.mappings:
        if item.normalized_end <= start:
            previous = item
        elif item.normalized_start < end:
            raise ValueError("cross-mapping-token")
        else:
            break
    if previous is None:
        return start, end
    delta = sum(
        (item.original_end - item.original_start) - (item.normalized_end - item.normalized_start)
        for item in normalization.mappings
        if item.normalized_end <= start
    )
    return start + delta, end + delta


