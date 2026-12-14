# When comments move a fault label

This is an offline audit of the released comment-insertion helper accompanying Haroon et al., *Assessing the Impact of Code Changes on the Fault Localizability of Large Language Models* (ICST 2026, arXiv 2504.04372v4). It does not reproduce the paper's model results.

A source-bound, prospectively frozen cohort of 128 Python programs yielded 1,536 paired transformations. Both helpers receive identical insertion sites, fixed comment strings and seeds. The proposed helper inserts from the end of the source backward, preserving the original positions of later insertions.

| Requested comments | Pairs | Archived helper: strict label errors | Contract unverified | Errors beyond two lines |
|---|---:|---:|---:|---:|
| 1 | 384 | 0 | 0 | 0 |
| 2 | 384 | 6 | 9 | 0 |
| 4 | 384 | 19 | 20 | 0 |
| 8 | 384 | 82 | 44 | 10 |

The proposed helper passes compilation, AST identity, token identity and exact label alignment on all 1,536 pairs: 107 corrected strict errors and zero introduced regressions. The 73 unverified archived-helper cases are a separate outcome, including one syntax failure; they are not counted as 73 additional label errors. Neither these fractions nor this selected cohort estimate deployment failure rates.

The independently checked supplied set tells a narrower story: 38 of 40 variants compile and align; two fail compilation. No strict line mismatch was observed in those 38 supplied variants. The new cohort's 107 mismatches must not be attributed to the supplied set or to published model predictions. Ten new-cohort errors exceed the evaluator's two-line scoring tolerance, but no model accuracy change has been measured.

The one-comment control has zero mismatches. Increasing insertion count exposes the forward-insertion bookkeeping issue in this diagnostic. This supports a preprocessing receipt check, not a general claim about fault-localization models.

The independent checker reconstructs original line identities using the saved insertion events. Fresh execution reproduced primary and secondary JSON byte for byte; all 13 frozen-file hashes remain unchanged. Code parsing and compilation do not execute source program bodies.

## Application

`receipt_cli.py` accepts a local JSON object with `code` and `line`, proposes a repaired comment insertion and emits a machine-readable receipt. It leaves the input untouched. It can be used as a dataset preflight step before localization scoring; it does not check dynamic behavior or prove semantic equivalence. A failed contract must be reviewed rather than silently accepted.

The original benchmark code retains its own notices and provenance. Zenodo's archive metadata and bundled helper license do not override notices inside individual programs. Publication must retain those notices and identify any additional redistribution obligations.
