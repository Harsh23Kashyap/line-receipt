# Line Receipt

A source-review desk for fault-localization preprocessing. Before evaluating whether a model finds a faulty line, check that a source transformation still labels that line correctly.

This source-bound extension of Haroon et al., *Assessing the Impact of Code Changes on the Fault Localizability of Large Language Models*, studies the released comment-insertion helper. It does not reproduce the paper's model accuracy. Read [FINDINGS.md](FINDINGS.md), the prospectively frozen [protocol](PROTOCOL.md), and [source notices](THIRD_PARTY.md).

A frozen cohort of 128 released Python inputs yields 1,536 paired transformations. The position-preserving repair corrects 107 strict label mismatches with zero introduced regressions; all repaired outputs satisfy this restricted token/AST/compilation contract. The unchanged helper has 73 separately unverified outputs, including one syntax failure. Of forty supplied variants, thirty-eight compile and align and two fail compilation. No raw model predictions were rescored.

## Run the study

Python 3.12 and Node 24:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verify_release.py
node check_projection.mjs
python -m http.server 4639 --directory site
```

The release verifier runs in a temporary copy, checks thirteen frozen file hashes, reproduces the complete primary and secondary outputs, and runs both independent checkers. Original saved observations stay untouched. No source program body, provider API or model is executed.

## Use the local receipt tool

Supply a JSON object with a `code` string and integer `line` (one-based):

```sh
.venv/bin/python receipt_cli.py input.json --strength 4 --seed 11 > receipt.json
```

The tool proposes a separate transformed source and a static receipt. It never overwrites the input. It cannot establish dynamic behavior preservation or general semantic equivalence. Exit status 2 means the restricted contract did not pass.

## Review application

Filter the saved cases, compare archived and repaired helpers, inspect line anchors and insertion sites, keep a browser-local note and export a source-bound JSON receipt. Search and filtering retain the current comparison explicitly as a pinned case, so switching the helper does not silently substitute a different example. No user code or notes are transmitted to a model or backend.

The browser reconstructs both outputs from saved original lines and insertion sites. All 3,072 reconstructed strings and hashes are checked against the scientific records. The primary input selection excludes the supplied first-five program paths. Counts describe this deterministic diagnostic cohort, not a deployment error rate or model gain. Source programs may share ancestors, and these checks exclude source introspection, traceback observations and performance.
