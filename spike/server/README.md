# UDPipe 1 vertical spike

This is a non-production evaluation service.
It does not change the mockup workflow.

## Requirements

Use Python 3.12 or a compatible Python version with an official `ufal.udpipe` wheel.
The pinned binding is UDPipe 1.4.0.1.
The model is Finnish-TDT UD 2.5, version 191206.
Read [MODEL-NOTICE.md](MODEL-NOTICE.md) before use.
The model license prohibits commercial use under its standard grant.
The user states that this project is non-commercial and open source.
The checkout has no tracked root license file.
Review attribution, share-alike, corpus, and dependency obligations before distribution.
The follow-up evidence and current production no-go are in [evaluation iteration 2](../../plans/udpipe-1-evaluation-2.md).

From the repository root, run:

```sh
sh spike/server/scripts/bootstrap.sh
sh spike/server/scripts/bootstrap-omorfi.sh
```

The Omorfi bootstrap installs `omorfi==0.10.0` and `pyhfst==1.4.1` in the same evaluation environment.
It downloads and verifies the official v0.9.12 language-model archive.
Omorfi is evaluation-only and is not loaded by the HTTP service.

The script creates the ignored `temp/udpipe-1-spike` environment and downloads the model there.
It verifies the model SHA-256.
No model or virtual environment belongs in Git.

## Run

```sh
PYTHONPATH=spike/server UDPIPE_MODEL_PATH=temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe temp/udpipe-1-spike/venv/bin/python -m udpipe_spike.server --port 8080
```

The service listens on `127.0.0.1` by default.
The health endpoint is `GET /health`.
The analysis endpoint is `POST /v1/analyze`.
One request returns the complete normalized result.
All enrichment is in the response.
No later request is needed.

Example request body:

```json
{"sourceLanguage":"fi","targetLanguage":"en","text":"Kissa nukkuu.","nonce":"optional-client-value"}
```

The spike supports Finnish source text and English target metadata.
English translations are unavailable.
No hosted parser, UDPipe 2, Trankit, or Marian component is called.

The service preloads one model and allows one parser call at a time.
Excess requests receive `503` with `analyzer-busy`.
There is no request queue, sentence cache, request-body logging, persistence, or analytics.
The HTTP access logger is disabled.
Responses use `Cache-Control: no-store`.
The service has no request deadline or external proxy timeout in this spike.
Use only in an isolated evaluation environment.

`POST /v1/reports` accepts only `suggestedFix`.
It returns `202` without persisting the suggestion.
It is a boundary test, not a production report service.

## Confidence and degradation

The normalized schema preserves token text, original Unicode character offsets, normalization mappings, UD fields, evidence, and statuses.
Raw UDPipe lemma, POS, morphology, and dependency values remain `unverified` unless a reviewed resource supports the learner field.
The adapter exposes only `reviewed` learner content.
Missing content is `null`, absent, or an empty list with `unavailable` status.
The response never contains a parser score or a calibrated probability claim.

The small resource pack derives from the curated mockup sentences.
It is not a general dictionary.
Gloss coverage is deliberately limited.
Idiom and correction rules are exact and conservative.
Corrections are unavailable in evaluated results.
Same-parser reparsing is not independent model evidence.
A triggered correction rule adds an allowlisted abstention warning.
The narrow [Omorfi adapter](udpipe_spike/omorfi.py) is for evaluation only.
It preserves ambiguity and does not automatically replace UDPipe output.

## Test

Unit tests do not import UDPipe:

```sh
PYTHONPATH=spike/server python3 -m unittest discover -s spike/server/tests -p 'test_unit.py' -v
PYTHONPATH=spike/server python3 -m unittest discover -s spike/server/tests -p 'test_http.py' -v
```

Real-model tests require the downloaded model:

```sh
PYTHONPATH=spike/server UDPIPE_MODEL_PATH=temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe temp/udpipe-1-spike/venv/bin/python -m unittest discover -s spike/server/tests -p 'test_model.py' -v
```

The model suite records known `kaupassa` lemma errors instead of hiding them.
Product fixture text is in [fixtures/fi.json](fixtures/fi.json).
The separate small diagnostic annotations are in [fixtures/fi-reviewed.json](fixtures/fi-reviewed.json).
They are single-pass manual annotations, not independent peer-reviewed gold.

Run the official UD 2.5 test evaluation and the fixture/Omorfi evaluation after downloading the pinned artifacts described in the follow-up:

```sh
PYTHONPATH=spike/server temp/udpipe-1-spike/venv/bin/python spike/server/scripts/evaluate_ud.py --model temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe --corpus temp/udpipe-1-spike/corpora/UD_Finnish-TDT-r2.5/fi_tdt-ud-test.conllu --scorer temp/udpipe-1-spike/tools/conll18_ud_eval.py --work temp/udpipe-1-spike/results/ud-full --output temp/udpipe-1-spike/results/ud-full.json
PYTHONPATH=spike/server temp/udpipe-1-spike/venv/bin/python spike/server/scripts/evaluate_fixtures.py --model temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe --omorfi-model temp/udpipe-1-spike/models/omorfi/omorfi.analyse.hfst --output temp/udpipe-1-spike/results/fixtures.json
PYTHONPATH=spike/server temp/udpipe-1-spike/venv/bin/python spike/server/scripts/privacy_probe.py --model temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe --python temp/udpipe-1-spike/venv/bin/python --output temp/udpipe-1-spike/results/privacy.json
```

## Benchmark

The benchmark draws seeded short fixtures or long evaluation sentences for each request.
It uses batch size one.
In-process mode includes normalization, analysis, enrichment, and response construction.
HTTP mode adds a new loopback connection and JSON serialization for each request.
Neither mode includes browser rendering or an external network.
Warm-up requests are excluded.
HTTP results include rejected requests, successful-request percentiles, status counts, throughput, and sampled server memory.
Concurrent runs demonstrate that immediate rejection is not production capacity.

```sh
PYTHONPATH=spike/server temp/udpipe-1-spike/venv/bin/python spike/server/scripts/benchmark.py --model temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe --mode in-process --length mixed-short --repetitions 500
PYTHONPATH=spike/server temp/udpipe-1-spike/venv/bin/python spike/server/scripts/benchmark.py --model temp/udpipe-1-spike/models/finnish-tdt-ud-2.5-191206.udpipe --mode http --length long --repetitions 200 --concurrency 8 --python temp/udpipe-1-spike/venv/bin/python
```

Percentiles use the nearest-rank method.
Cold time includes process and model initialization.
The HTTP cold timer ends after the first successful health response.
Only JSON metadata is printed.
The benchmark does not save sentence outputs or latencies keyed by sentence.

The TypeScript compatibility adapter is [udpipe-spike-adapter.ts](../../mockup/src/lib/udpipe-spike-adapter.ts).
It deliberately does not satisfy the old required string fields with invented values.
The current UI cannot consume degraded results without a later null-handling change.
