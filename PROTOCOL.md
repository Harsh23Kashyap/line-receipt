# Fault-label alignment after comment insertion

14 December 2026. Prospective bounded artifact audit and repair experiment, frozen before invoking transformation functions or computing alignment outcomes. Primary source: Haroon et al., arXiv2504.04372v4 / Zenodo18803969. The paper studies fault localization after semantic-preserving changes. This project evaluates an offline label/transform contract, not model reasoning or the paper's aggregate accuracy.

## Original artifact and contract

The checksum-verified Zenodo archive has45,102,840bytes and MD5 28cbddfab928db204d8e1d7e8c279835. Record metadata says CC BY4.0; bundled software LICENSE says MIT, copyright2024. Preserve attribution and both scopes. The full generator, both evaluators, root and artifact READMEs, installation and license were read. No bundled model pipeline or unreviewed program body is executed.

The source comment helper inserts comments and returns a new faulty line. The evaluators strip code and accept predictions within two lines. We keep strict token-anchor alignment separate from the upstream +/-2 scoring tolerance. Do not claim every shifted label changes that relaxed score or that this archive is the exact artifact used for all published model outcomes.

## Primary input census selection

Four released faulty Python directories: BooleanLogic, MisplacedReturn, OffByOne, OperatorSwap. Exclude the20program paths selected into the supplied first5 cohorts for these faults. Within each directory, sort remaining filenames by SHA256('receipt-audit-v1/'+fault+'/'+filename). Take the first32 eligible rows per fault. Eligibility is fixed before mutation: required string buggy_code and integer valid line_no; ast.parse succeeds under Python3.12; the labeled original line contains at least one significant lexical token. Record every structural exclusion encountered and the selection manifest. No label outcome or model response enters selection. Code is stripped as in the source pipeline. No candidate source program is executed.

128base cases x strengths1,2,4,8 x seeds11,29,47 =1,536matched transformation pairs. Each side gets the same original code, source label, seed and fixed single-line '# receipt audit comment N' strings. Fixed comments isolate bookkeeping from model-generated snippet quality; they are not new misleading-comment model outputs. If a helper inserts fewer comments than requested, retain it and report the actual number.

Source arm executes the unchanged source insert_comments_str function, extracted from the checksum-bound generator AST without importing model/provider code. Its ast/autopep8/random dependencies are real. Candidate computes the same source insertion positions with the same random seed, inserts from the last position backward, and reports the count before the source label. Keep the raw source and candidate code/labels; never overwrite archived inputs. Do not silently edit the original helper.

## Primary outcome and controls

Tokenize both original and transformed code. Ignore encoding, comments, whitespace/newline, indent/dedent and end markers for token alignment. Require the exact significant (type,string) sequence to be identical before using its one-to-one token positions as a receipt. Every significant token originally on the labeled line must map to the same transformed line. This is the expected strict label. If tokens differ, mapping is ambiguous, or parsing/compilation fails, do not silently count the row as correct: retain and classify it separately.

Also compare ast.dump(include_attributes=False) and Python compilation for each arm. AST agreement plus token identity are evidence for this restricted comment-only contract, not a universal semantic-equivalence proof; source introspection, line numbers, tracebacks and performance observations are excluded. No dynamic program execution, arbitrary variable-renaming or dead-code semantic claim.

Report strict alignment errors, abs(line error)>2, syntax/compilation failures, token/AST changes, and unverified rows separately. Main paired comparison: count fixed errors and introduced regressions on the full predetermined1,536pairs, with denominators and a four-fault breakdown. No CI or population inference is required for a deterministic diagnostic cohort; do not describe error fractions as a deployment failure probability.

Strong control: an independent direct old-to-new line map from the exact reconstructed insert-event list. It must match token receipts wherever those are verifiable. A source helper run with one insertion is a low-strength control; it is not assumed correct in advance.

## Separate released-pregeneration audit

Audit every supplied commented variant under spm_<fault> and spm_<fault>_strength4 with a corresponding first5 source case, excluding result/window files. Expected40pairs. No recomputation or model inference. Compare raw versus stripped code conventions, strict token/AST receipts and line labels. Classify invalid or changed code explicitly. This secondary audit is not a fresh model benchmark, and a helper fixture issue alone does not establish a paper-wide accuracy error.

## Reproduction and validation

Freeze protocol, cohort, acquisition/provenance hashes, source helper, loader, candidate, checker and runner before collection. Preserve first outputs in Git before fresh reproduction. Independently reconstruct insertion events without relying on returned labels; replay token correspondence and compile/AST receipts. Confirm selected128 cases do not overlap source first5 paths. Require both collections to agree on all nontiming decisions and code hashes. Preserve failures and version any correction rather than silently revising the frozen experiment.

## Application

A source-bound review desk aligns source/changed code and labels, shows strict versus relaxed tolerance, and exports a quarantine/repair receipt. A custom local calculation is separate from saved research. Do not auto-edit a professor's repository, send an issue, email, call a model, delete files or publish a claim of general model improvement. A useful repair tool and audited inputs are the intended result, including any negative result.
