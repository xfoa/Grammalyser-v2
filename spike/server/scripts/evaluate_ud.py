import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import time

from udpipe_spike.engine import UDPipeEngine
from udpipe_spike.normalization import normalize


def load_scorer(path):
    spec = importlib.util.spec_from_file_location("conll18_ud_eval", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_sentences(path):
    sentences = []
    comments = []
    rows = []
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.startswith("#"):
                comments.append(line)
            elif line.strip():
                rows.append(line)
            elif rows:
                sentences.append((comments, rows))
                comments = []
                rows = []
    if rows:
        sentences.append((comments, rows))
    return sentences


def sentence_text(comments, rows):
    for line in comments:
        if line.startswith("# text = "):
            return line[len("# text = "):].rstrip("\n")
    forms = [row.split("\t")[1] for row in rows if row.split("\t")[0].isdigit()]
    return " ".join(forms)


def sent_id(comments):
    for line in comments:
        if line.startswith("# sent_id = "):
            return line[len("# sent_id = "):].strip()
    raise ValueError("missing sent_id")


def strip_metadata(conllu):
    rows = []
    token_offset = 0
    block_max = 0
    for line in conllu.splitlines() + [""]:
        if not line:
            token_offset += block_max
            block_max = 0
            continue
        if line.startswith("#"):
            continue
        columns = line.split("\t")
        if columns[0].isdigit():
            columns[0] = str(int(columns[0]) + token_offset)
            if columns[6].isdigit() and columns[6] != "0":
                columns[6] = str(int(columns[6]) + token_offset)
            block_max = max(block_max, int(line.split("\t")[0]))
        elif "." in columns[0]:
            base, empty = columns[0].split(".")
            columns[0] = f"{int(base) + token_offset}.{empty}"
        else:
            start, end = columns[0].split("-")
            columns[0] = f"{int(start) + token_offset}-{int(end) + token_offset}"
            block_max = max(block_max, int(end))
        rows.append("\t".join(columns))
    return "\n".join(rows) + "\n"


def merge_roots(conllu):
    lines = conllu.splitlines()
    roots = [index for index, line in enumerate(lines) if line.split("\t")[0].isdigit() and line.split("\t")[6] == "0"]
    for index in roots[1:]:
        columns = lines[index].split("\t")
        columns[6] = lines[roots[0]].split("\t")[0]
        columns[7] = "dep"
        columns[8] = f"{columns[6]}:dep"
        lines[index] = "\t".join(columns)
    return "\n".join(lines) + "\n", max(0, len(roots) - 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--scorer", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--limit", type=int)
    arguments = parser.parse_args()
    work = Path(arguments.work)
    work.mkdir(parents=True, exist_ok=True)
    corpus = Path(arguments.corpus)
    scorer = load_scorer(arguments.scorer)
    engine = UDPipeEngine(arguments.model)
    pipeline = engine._udpipe.Pipeline(
        engine._model,
        "tokenize",
        engine._udpipe.Pipeline.DEFAULT,
        engine._udpipe.Pipeline.DEFAULT,
        "conllu",
    )
    sentences = read_sentences(corpus)
    if arguments.limit is not None:
        sentences = sentences[:arguments.limit]
    system_lines = []
    selected_gold_lines = []
    failures = []
    counts = Counter()
    root_repairs = 0
    started = time.perf_counter()
    for comments, rows in sentences:
        text = sentence_text(comments, rows)
        identifier = sent_id(comments)
        error = engine._udpipe.ProcessingError()
        output = pipeline.process(text, error)
        if error.occurred():
            raise RuntimeError(f"UDPipe failed on {identifier}")
        system_lines.append(output)
        selected_gold_lines.extend(comments + rows + ["\n"])
        with (work / "current-gold.conllu").open("w", encoding="utf-8") as gold_file:
            gold_file.write("".join(comments + rows) + "\n")
        merged, repairs = merge_roots(strip_metadata(output))
        root_repairs += repairs
        with (work / "current-system.conllu").open("w", encoding="utf-8") as system_file:
            system_file.write(merged + "\n")
        with (work / "current-gold.conllu").open(encoding="utf-8") as gold_file, (work / "current-system.conllu").open(encoding="utf-8") as system_file:
            metrics = scorer.evaluate(scorer.load_conllu(gold_file), scorer.load_conllu(system_file))
        failed = [name for name in ("Tokens", "Lemmas", "UPOS", "UAS", "LAS") if metrics[name].f1 != 1.0]
        if failed:
            counts.update(failed)
            failures.append({"sentId": identifier, "failedMetrics": failed, "textSha256": hashlib.sha256(text.encode()).hexdigest()[:16]})
    gold_path = work / "all-gold.conllu"
    system_path = work / "all-system.conllu"
    gold_path.write_text("".join(selected_gold_lines), encoding="utf-8")
    system_path.write_text("\n".join(merge_roots(strip_metadata(output))[0] for output in system_lines) + "\n", encoding="utf-8")
    with gold_path.open(encoding="utf-8") as gold_file, system_path.open(encoding="utf-8") as system_file:
        metrics = scorer.evaluate(scorer.load_conllu(gold_file), scorer.load_conllu(system_file))
    names = ("Tokens", "Sentences", "Words", "UPOS", "UFeats", "Lemmas", "UAS", "LAS")
    result = {
        "source": "https://github.com/UniversalDependencies/UD_Finnish-TDT/tree/r2.5",
        "split": "fi_tdt-ud-test.conllu only; no training or development rows loaded",
        "corpusSha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "scorer": "ufal/conll2018 conll18_ud_eval.py",
        "sentenceCount": len(sentences),
        "elapsedSeconds": round(time.perf_counter() - started, 3),
        "internalSentenceBoundaryRootRepairs": root_repairs,
        "metrics": {
            name: {
                "precision": round(metrics[name].precision * 100, 4),
                "recall": round(metrics[name].recall * 100, 4),
                "f1": round(metrics[name].f1 * 100, 4),
                "alignedAccuracy": None if metrics[name].aligned_accuracy is None else round(metrics[name].aligned_accuracy * 100, 4),
            }
            for name in names
        },
        "sentencesWithFailures": dict(sorted(counts.items())),
        "failures": failures,
    }
    Path(arguments.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "failures"}, indent=2))


if __name__ == "__main__":
    main()
