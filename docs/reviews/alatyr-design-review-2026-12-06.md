# Design review of `docs/design/alatyr.md`

**Date:** 2026-12-06
**Subject:** `docs/design/alatyr.md` (commit `fa00d95 design init`)
**Reviewers:** Claude (Opus 5.5) and codex-cli 0.174.0 (`codex exec --sandbox read-only`). The reviews were independent: codex got only the document, not Claude's findings.

## Contents

1. [Claude review (consolidated)](#1-claude-review-consolidated): Claude's own review merged with the codex findings; each item says who found it.
2. [Codex review (as is)](#2-codex-review-as-is): the original codex report, unedited apart from translation.
3. [Codex review, round 2 (as is)](#3-codex-review-round-2-2026-12-08-as-is): the second codex run over the revised design, unedited apart from translation.
4. [Codex review, round 3 (as is)](#4-codex-review-round-3-2026-12-25-as-is): the third codex run over the design after the round-2 decisions, unedited apart from translation.
5. [Opus 5.5 review (as is)](#5-opus-55-review-2026-12-25-as-is): an independent run over `d26fadb`, unedited apart from heading levels.
6. [Codex review, round 4 (as is)](#6-codex-review-round-4-2026-12-25-as-is): the fourth codex run, over `d26fadb`, unedited apart from heading levels and link targets.
7. [Opus 5.6 review (as is)](#7-opus-56-review-2026-12-25-as-is): an independent run over `d26fadb`, unedited apart from heading levels.
8. [Comparison of sections 4 to 7](#8-comparison-of-sections-4-to-7): which problem each review found, and what was checked by running it.

---

## 1. Claude review (consolidated)

Claude and codex found the main problems independently of each other.

### Blockers: the pipeline gate can be bypassed

1. **In the example, the review is bound to a commit that does not exist yet** (`alatyr.md:350`, `:357`). The `review` step requires `binds: commit`, and `git.commit` is allowed only after the review. If `commit` means the current HEAD, the verdict refers to the old commit and lets an unreviewed index through. If it means the future commit, the step never opens. Found by both. **Fix:** bind `review-verdict` to `tree` (the index hash) with kind `independent`.

2. **`CLOSED` ignores predecessors** (`:380`, `:405`). The state is defined only by the step's own evidence. Example: a file changes after the review. The tree hash changes and `tests` go stale, but `review` stays closed. `may_write(git.commit)` looks only at `review` and allows a commit with tests that were never run. Found by both. **Fix:** one recursive state evaluator for `check`, `next_steps`, `tree` and `may_write`. A step is `CLOSED` only when the whole chain before it is closed.

3. **The loop has no effect on states** (`:365-368`). After a failed review, `tests` and `checks` still hold valid evidence, so `back_to` reopens nothing. `next_steps` offers `review` again on the same tree, forever. Rounds are counted by the number of distinct bindings, not by attempts. Old failures on other trees can exhaust the limit of a new run before its first attempt. To count rounds, the provider must return history, not just the latest value, but this is not stated anywhere. The `Open` type cannot express a handoff to the owner (`on_exhausted`). Found by both.

4. **Conflicting evidence** (`:291-301`). It is undefined what happens when the same tree has both a `pass` and a later `fail`. Any `pass` found closes the step. The `Evidence` record has no session field, so the scope of `OBSERVED` cannot be checked. Found by codex.

5. **Time can pass between `may_write` and the write (TOCTOU, `:407`).** The index can change after a successful check. The adapter needs a contract: the write is performed on the checked snapshot, or the check is repeated. Found by codex.

### Major

- **`Edge.condition` and `Node.attrs` are `Mapping`s inside a frozen dataclass** (`:159`, `:174`). Such objects are not hashable and can be mutated from outside. Yet `condition` is part of the edge key. A canonical immutable form is needed. Found by both.
- **Merging edges loses the origin of individual supports** (`:177`). `Support` has no `origin` of its own, so an `INFERRED` citation looks like the basis of an author edge. The order "validate first, then merge" is not specified. Found by both.
- **`gap` placeholder nodes contradict the ontology and the trust rules** (`:179`):
  - an edge to a `gap` violates `to: [test]`;
  - the `gap/` id space is not reserved;
  - an edge to a `gap` may count as coverage;
  - Claude's addition: a `PROPOSED` edge to an unknown id creates a node from model output. This breaks the rule at `:182`. Such edges should be rejected, not turned into a `gap`.
- **The ontology cannot express the relations from the Traceability section** (`:421-425`). Claude found the first two problems, codex the third:
  - `cites (any → …)`: the ontology syntax has no `any`;
  - `has` (specification → requirement → scenario): the `from`/`to` lists are multiplied out, so `requirement → requirement` is allowed too;
  - the direction of `approved_by` (spec → decision) contradicts "backward over `approved_by`" at `:258`.
- **Answers are not deterministic, while the JS version must match Python on a shared corpus.**
  - `graphlib.TopologicalSorter` yields an order that depends on insertion order.
  - There is no tie-breaking rule for the shortest path or for the path in `reach`.
  - "Every cycle" (`:248`) means enumerating all elementary cycles, whose number grows exponentially. Strongly connected components plus one normalized cycle are more sensible.
  - An explicit order is needed, for example Kahn with lexicographic choice.
  - Found by both.
- **Conditions (`condition`) and `trust` are underspecified.**
  - It is unclear whether an edge with a condition applies when `when` is empty, and what to do with a missing key.
  - Nothing says how to enumerate branches for the acyclicity check.
  - A soft `requires` is not modeled.
  - `path`, `neighbourhood`, `orphans` and `blocking` do not accept `when`/`trust`.
  - `cycles(graph)` does not receive the ontology, though it needs the `acyclic` flag.
  - Found by both.
- **Stamp and derived states** (`:306-317`):
  - the Stamp does not record the relation and direction for `basis`;
  - if `D1` is replaced by `D2` with the same digest, the digest set does not change and the substitution goes unnoticed;
  - nothing says where a node's digest comes from or what the evidence digest is compared against for `evidence-changed`;
  - there is no precedence when several states apply at once;
  - the states at `:42` (closed/open/blocked/changed since review) do not match the table (verified/draft/…).
- **The `d1` digest format is underspecified** (`:302`). The order of parts, path normalization and length format are not defined. It is unclear what to do with unpaired or nested markers and with a marker inside a code block. An arbitrary marker can exclude hand-written text from the digest.
- **YAML subset:**
  - the example `loop: {…, on_exhausted: {role: owner}}` (`:351`) is a nested flow mapping, while only flow collections of scalars are declared. Found by both;
  - `parse` returns plain `str`/`dict` yet promises strings for every node (`:531`). This is a contradiction;
  - `Field` cannot describe a record with fields of different types;
  - duplicate keys, empty values (`key:`) and trailing-newline handling in `|` (chomping) are undefined;
  - an `int` above 2^53 cannot be represented exactly in JS.
- **Undefined types:** `Declaration` (`:231`), `Finding`, `EvidenceKind`, `Region`. Nothing says what key indexes `providers: Mapping[str, Provider]`. It is unclear when a step without `closes_by` (`commit`) closes. The `repeats` field and the notion of a "stage" are mentioned but not described.

### Minor

- `:3-4`: the status is "Draft for review" and at the same time "no choice is open".
- Decision codes are mixed: `D-ENGINE-*` and `D-ALATYR-*`. The "(a)" suffixes refer to options that are not in the document.
- `ontology.load` uses `yamlsub`, but in the import table (`:122`) ontology has only `model`.
- Both `next` and `next_steps` appear in different places. `diff` is in both `query` and `report`. `save` implies I/O inside the library, although the library is declared to have no I/O of its own.
- In the plan:
  - there is no phase for the HTML explorer;
  - the phase 1 acceptance criteria lack `may_write` (neither allow nor deny) and pipeline compilation errors;
  - the dump check "two builds of the same input" will miss a dependency on declaration order.
- The pipeline render does not promise to output `loop`, `on_exhausted` and `repeats`.

### What to fix first

Blockers 1–3. This is one change: define "closed" recursively, bind the review to `tree`, describe how `loop` reopens steps and how rounds are counted, and fix the example. Then close the most important gaps for the JS version: the canonical edge key, deterministic order, condition semantics, and the `Declaration`/`Finding` types.

---

## 2. Codex review (as is)

### Blocking

1. **Pre-commit requires a commit before it is allowed to create one.** `review-verdict` is bound to `commit`, and `git.commit` is allowed only after the review. If `commit` means the current `HEAD`, a verdict on the old commit can let an unreviewed index through. If it means the future commit, the step never unblocks. Bind the review to the index tree and, before creating the commit, check that the operation uses exactly that tree. [The pipeline module, lines 344–357, 405–408](../design/alatyr.md#L344)

2. **An old `pass` can outlive a new `fail`, and the evidence record does not identify the session.** A provider may return two `tests` results for the same tree. Searching for any matching `pass` closes the step after a failure, and `RunContext.session` alone cannot tell an observation from a past session. Add scope and attempt order to the record, define the authoritative source and the conflict resolution rule. State that all `closes_by` are mandatory and that the binding kind must match too. [Evidence and derived state, lines 273–301](../design/alatyr.md#L273)

3. **The step state admits two incompatible readings.** `CLOSED` is described through the step's own evidence, while `check` requires closed predecessors. On a chain `A → B → C`, an old `pass` on `B` can close `C` and allow a write while `A` is open. Define one recursive evaluator for `check`, `tree`, `next_steps` and `may_write`. The `CLOSED` state must require the whole applicable chain to be closed and the step's own requirements to be met. [The pipeline module, lines 379–411](../design/alatyr.md#L379)

4. **The loop limit counts content changes instead of attempts.** Three `fail` reviews of the same tree consume one round. Two old `fail`s on other trees can exhaust a new run before its first attempt. Count completed attempts by run, loop instance and round identifiers. Define which result counts as a failure and what happens when there is a `pass` after the limit is exhausted. [The pipeline module, lines 365–368](../design/alatyr.md#L365)

5. **The back edge does not reopen steps and cannot be represented in the `next_steps` result.** After a review fails on the same tree, `tests` and `checks` still hold valid results. `next_steps` will either offer the review again or return an empty result on `EXHAUSTED`. The `Open` type also does not distinguish a handoff to the owner from an ordinary step. Define the retry scope and the rules for reusing evidence. Return typed next-action variants, including the handoff to the owner. [The pipeline module, lines 365–409](../design/alatyr.md#L365)

6. **The write permission is not tied to the snapshot that is actually written.** Between a successful `may_write` and the Git call, another process can change the index. Moreover, one call may read several providers on different snapshots. Fix one immutable snapshot of context and evidence per decision. In the adapter contract, require the write to happen on the checked snapshot or a re-check when the snapshot changes. [Evidence and derived state, lines 282–292; The pipeline module, lines 405–412](../design/alatyr.md#L405)

### Major

1. **Cross-stage independence cannot be expressed in the schema.** A step has a `role` but no `stage`, and `repeats` is only mentioned. On a handoff between stages with the same role, one implementation will accept `OBSERVED` and another will require `INDEPENDENT`. Describe stage boundaries, allowed evidence producers and `repeats` semantics. Validate cross-stage requirements at compile time. [Evidence and derived state, lines 293–301; The pipeline module, lines 360–363](../design/alatyr.md#L360)

2. **A stamp can stay `verified` after its basis changes.** Replacing decision `D1` with `D2` with the same digest keeps the digest set the same. `approved_by` points from the specification to the decision, although the basis is described through predecessors. Store in the basis the relation, the direction and an `id → digest` mapping. Also compare additions, removals and target changes. Define the choice among several stamps and the precedence of `changed-after-review`, `basis-changed` and `evidence-changed` when they change at the same time. [Evidence and derived state, lines 306–319; Traceability, lines 421–430](../design/alatyr.md#L306)

3. **Digest canonicalization allows different bytes and hidden changes.** The order of parts, path encoding, length format and rules for binary parts are not defined. If marker recognition accepts an arbitrary ID, a hand-written fragment can be excluded from the digest, and the render check may reconcile only the regions it knows. Describe the `d1` byte format and the handling of duplicate paths and malformed markers. Check the full set of allowed regions and add shared reference digests. [Evidence and derived state, lines 302–305; Rendering and reports, lines 449–461](../design/alatyr.md#L457)

4. **The trust policy diverges from the queries and the first adapter.** `neighbourhood`, `orphans` and `blocking` do not accept `trust`. When the threshold is lowered, `PROPOSED` formally passes the filter, although it must not take part in the graph until confirmed. Prose `cites` at the `INFERRED` level may not count when checking that a decision is cited. Define a filtering matrix for all operations and explicit settings for the akmon checks. Introduce a separate viewing mode for proposals. [Data model, lines 184–186; Queries, lines 242–255; Traceability, lines 426–430](../design/alatyr.md#L242)

5. **Conditional and soft dependencies lack a complete contract.** For `{"goal": "exam"}` it is unclear whether the relation is active when `when` is empty. `path` does not accept `when` and can build a route from mutually exclusive branches. A soft `requires` has no flag that would exclude it from blocking. Define condition matching, behavior on an unknown value and the bounds of branch checking. Carry the context through traversals, ordering, checks and gates. Define a schema for dependency strength. [Consumers, line 98; Data model, lines 168–174, 213–216; Queries, lines 242–255](../design/alatyr.md#L242)

6. **Merging loses the origin of individual supports, and the key is not canonical.** After merging `AUTHOR` with `INFERRED`, a card may show a weak source's citation as the basis of an author edge. A condition as a `Mapping` also needs an explicit structural key. Validate each declaration before merging, keep the origin at the support level, and define the canonical condition key, deduplication and ordering of supports. [Data model, lines 161–178; Building a graph, lines 231–234](../design/alatyr.md#L177)

7. **A gap must be kept and at the same time violates the ontology constraints.** If `covered_by` points to a missing test, replacing the target with a `gap` violates `to: [test]`. If the edge is kept, it may satisfy the coverage check by mere existence. Reserve an ID space for gaps, define the check of known endpoints and the representation of both missing endpoints. Explicitly exclude unresolved relations from satisfying requirements and define how the pipeline reports them. [Data model, lines 179–181, 203–206; Building a graph, lines 231–235; Traceability, lines 429–435](../design/alatyr.md#L231)

8. **Edge direction and path selection rules diverge.** With `approved_by: specification → decision`, searching backward from a specification will not find its decision. For `after`, it is not specified which end is the predecessor in `order`. On a graph with two shortest paths, Python and JS may choose different answers. Define the direction of each relation, fix the provenance example and define tie-breaking. Clarify which cycles are enumerated and how their paths are normalized. [Queries, lines 245–259; Traceability, lines 421–425](../design/alatyr.md#L245)

9. **Frozen objects contain mutable data, and ID conflicts are undefined.** Mutating the `condition` dict passed in after the build can desynchronize the indexes and the dump. Two `Node`s with the same ID and different `kind` can produce a result that depends on declaration order. Take immutable snapshots of nested values, define a duplicate node policy and validate edges after all IDs are resolved. [Data model, lines 143–174; Building a graph, lines 223–235](../design/alatyr.md#L143)

10. **The YAML in the examples goes beyond the declared grammar.** `loop: {back_to: tests, rounds: 2, on_exhausted: {role: owner}}` contains a nested flow mapping, although flow collections are declared as collections of scalars. One loader will accept the reference, another will reject it. Rewrite the example in block form or allow recursive flow collections and pin it in the corpus. [The pipeline module, line 351; The data format, lines 470–474](../design/alatyr.md#L351)

11. **The YAML grammar, typing and round-trip do not agree yet.** For a repeated `writes` key it is not specified whether it is rejected or overwritten. `emit` with a plain `|` will change a string that has no trailing newline. The integer `9007199254740993` is exactly representable in Python but is rounded with JS `Number`. Pin down duplicates, empty values, indentation, escapes, folding and chomping, the lexical forms of numbers and a shared `int` range. Compare the structure against a full YAML parser without implicit typing. [The data format, lines 470–484; yamlsub, lines 506–535](../design/alatyr.md#L525)

12. **The public YAML API lacks the data for the promised diagnostics and schema.** `parse` returns plain containers, and `typed` gets only the value and a `where` string. For two identical scalars on different lines, that is not enough to recover the position of a specific field. `Field.item` also cannot describe the `loop` record with fields of different types, and a missing field cannot be passed as a `Value`. Introduce a parse result with a position table by path and describe record schemas, missing fields and unknown keys. For the stamp, specify an explicit conversion of the typed record to a `Value`. [yamlsub, lines 506–536](../design/alatyr.md#L506)

13. **The public API is not closed.** `cycles` must know `acyclic`, but it gets only a `Graph`, described as an index of nodes and edges. So two implementations may check different sets of relations. `may_write` must deny an unknown write, although `Verdict.step` requires an existing step identifier. Define how the ontology is stored or pass it explicitly, define the result of a write check, and publish the `EvidenceKind`, `Finding`, `Region` and `Stamp` types and the state evaluation function. [Architecture, lines 119–129; Queries, lines 245–250; The pipeline module, lines 372–408](../design/alatyr.md#L372)

14. **The plan lets an implementation with gate defects be accepted and does not cover all promised deliverables.** The trunk can pass without a scenario of an allowed and a denied `may_write`. The dump check on two builds of the same input will miss a dependency on declaration permutation. There is no phase for the HTML explorer, and the akmon and azvedi integrations have no observable acceptance criteria. Add end-to-end scenarios for allowing and denying a write, evidence conflicts, retries and handoff to the owner. For the corpus, define the representation of results and errors, reference bytes, permutation checks and adapter acceptance criteria. [Rendering and reports, line 447; Packaging, lines 548–552; Plan, lines 560–587](../design/alatyr.md#L560)

### Minor

1. **Function names and owners diverge.** `next` appears in the description and `next_steps` in the signature, `diff` belongs to both the queries and `report`, and `save` implies library I/O without a described API. A host cannot tell which imports are stable. Consolidate them into one list of exports and assign file writing to the adapter. [Architecture, lines 123–129; Queries, line 255; The pipeline module, line 375; Rendering and reports, lines 445–446](../design/alatyr.md#L440)

2. **The pipeline prose render does not promise to show loops and repeated checks.** A generated document can pass reconciliation with the render and still not tell the operator the round limit or the recipient role on exhaustion. Include `loop`, `on_exhausted` and `repeats` in the render contract and check them in the trunk reference output. [Rendering and reports, line 442; Plan, lines 562–566](../design/alatyr.md#L442)

## 3. Codex review, round 2 (2026-12-08, as is)

Second codex run over the revised design (after the D-ALATYR decisions of round 1). Line references point to the design as of 2026-12-08.

### Blocking

1. **`may_write` permits a write before the step's own check is run.** `check` permits a step to run in the `OPEN` state, and `may_write` returns the same permission. A step with `writes: [publish]` and its own review check gets permission to publish while its predecessors are closed and the review is missing. The compiler also accepts a root action step with `writes` and no requirements. Separate the permission to run from the permission to write. For a write, check the explicitly declared requirements and the whole predecessor chain. If an unconditional write is needed, declare it explicitly. [Line 104](../design/alatyr.md), [line 813](../design/alatyr.md), [line 958](../design/alatyr.md), [line 998](../design/alatyr.md)

2. **The write permission is not tied to the whole verified operation.** `gate` collects several `Source`s, while `perform` re-reads one and calls the function without arguments. If the content and the publish permission come from different sources, a change to the permission after the verdict will go unnoticed. The write function may also take a different object. In A.1, the final index check leaves a window before the actual write in which the index may change. Bind the permission to the operation, its target and all required bindings. Pass them to an operation that itself records the verified data and atomically checks the write conditions. For Git, check this path through `commit` with CAS, and describe `check_index` as a preliminary check. [Line 107](../design/alatyr.md), [line 1138](../design/alatyr.md), [line 1152](../design/alatyr.md), [line 1168](../design/alatyr.md), [line 1514](../design/alatyr.md)

3. **The workflow lock does not take part in the write permission.** `stages` may return `BLOCKED` for `release`, but `gate` and `may_write` accept a separate `Pipeline`. With a local pass of the `release` checks, its write is permitted without CI attestation. In addition, a stored attestation of an intermediate stage may close it according to the `StageState` description, even if its predecessor is now blocked. Introduce a write check that takes the workflow and the current stage into account. Compute a stage's `CLOSED` only after all predecessors are confirmed on a consistent snapshot. [Line 938](../design/alatyr.md), [line 1064](../design/alatyr.md), [line 1083](../design/alatyr.md), [line 1169](../design/alatyr.md)

4. **An attestation can be assembled from the verdicts of another evaluation.** `Verdict` has the step name and bindings, but no pipeline, run, session or evaluation identifiers. `attest` receives them separately or not at all. Closed steps of another pipeline with the same names, or the results of two calls with identical `bindings`, satisfy the described check. Let `attest` accept a single evaluation result with an identifier and declaration revision, the run, the session and the full set of unique steps, or let it perform the evaluation itself. On the workflow side, verify the origin of the attestation, including the stage and the authorized issuer. [Line 936](../design/alatyr.md), [line 957](../design/alatyr.md), [line 989](../design/alatyr.md), [line 1020](../design/alatyr.md), [line 1083](../design/alatyr.md)

5. **The `develop → ci` handoff does not confirm that a verified commit was created.** `attest` ignores the action step `commit`. An attestation can be issued after review and before the write. If `binds: commit` is taken from this snapshot, the attestation points to the previous `HEAD`. CI either opens for the previous commit or stays blocked after the correct one is created. The root `develop` also lacks a rule for its own binding. Define the contract of each edge, and a confirmation of the write result that links the verified tree and the parent commit to the commit that was created. [Line 105](../design/alatyr.md), [line 822](../design/alatyr.md), [line 1020](../design/alatyr.md), [line 1044](../design/alatyr.md), [line 1503](../design/alatyr.md)

6. **The last failure in a loop can hide a `Handoff`.** In the chain `tests → review`, the last failure reopens `tests`. Then `review` gets `BLOCKED`, because this check comes before `EXHAUSTED`. `next_steps` again offers `tests`, and the limit does not stop the loop. A later pass on the same binding also removes the reopening under the "last record" rule, although the new round requires a change. Compute the loop state before the step traversal, separately define the stop and the authority to resume. In acceptance, check the last failure on an unchanged binding and a late `pass`. [Line 108](../design/alatyr.md), [line 825](../design/alatyr.md), [line 848](../design/alatyr.md), [line 1002](../design/alatyr.md), [line 1372](../design/alatyr.md)

### Major

1. **The diff review of staged changes is bound only to the tree.** If `HEAD` changes before `gate` is called while the index stays the same, the review still applies. CAS then uses the new `HEAD`, and the actual diff against the parent differs from the one that was verified. Bind the review of the diff to the pair `(parent_commit, staged_tree)` and use the same pair for the write. Check for a change of `HEAD` both before and after the evaluation. [Line 1150](../design/alatyr.md), [line 1404](../design/alatyr.md), [line 1493](../design/alatyr.md)

2. **The boundaries of evidence reuse are not defined.** `OBSERVED` is described as an observation of its own run, but the filter checks only the session. With the same session, name and binding, a new run or a neighbouring stage can accept the earlier `pass`. `repeats` checks only that the name is present in the local `closes_by` and does not confirm re-execution. Scope `OBSERVED` to the run and the stage instance. For `INDEPENDENT`, explicitly define the conditions for reuse and the trusted issuers. If `repeats` means a mandatory re-check, bind it to the declared handoff contract. [Line 106](../design/alatyr.md), [line 122](../design/alatyr.md), [line 623](../design/alatyr.md), [line 636](../design/alatyr.md), [line 865](../design/alatyr.md)

3. **The loop boundary and the counting unit allow different implementations.** "All steps between" allows capturing an extra step that happens to sit between `back_to` and `review` in topological order. Two requirements of one review with different providers and bindings may spend one round or two. Define the span through reachability from `back_to` to the closing step. Define an explicit failure signal and an attempt identifier, rules for overlapping loops, and the permitted range of `rounds`. [Line 648](../design/alatyr.md), [line 850](../design/alatyr.md), [line 1008](../design/alatyr.md)

4. **`seq` has no unambiguous order for ties and no common Python/JS range.** Two verdict evidence records with the same `seq` and different outcomes leave the choice to the implementation. The distinct JSON numbers `9007199254740992` and `9007199254740993` collapse into one JS `Number`. The same problem exists for stamps. Fix the uniqueness scope and a safe range for `seq` on the direct API and when reading fixtures. Reject conflicting records with the same number. [Line 604](../design/alatyr.md), [line 642](../design/alatyr.md), [line 715](../design/alatyr.md), [line 1342](../design/alatyr.md)

5. **`include` reuses evidence together with the step's code.** Two instances of a fragment get different ids but keep the same requirement names. When the other fields match, one `pass` closes both, even if the instances are meant to check different targets. Define how an instance passes its own name or binding, and make shared evidence explicit. Add a case with two instances and a result from only one of them. [Line 642](../design/alatyr.md), [line 920](../design/alatyr.md), [line 1396](../design/alatyr.md)

6. **The pipeline policy is fixed in the core.** The shared `RunContext` defines `run` as passing the pipeline up to the write, and the core section sets the `OBSERVED` rules for step order and the `INDEPENDENT` rules for stage boundaries. A consumer evaluating an ordinary node is forced to model a pipeline session or to override the core semantics. Leave the evidence records and the matching by the supplied policy in the core. Fix the rules for run, session and hand-off in `pipeline` and `workflow`. [Line 53](../design/alatyr.md), [line 102](../design/alatyr.md), [line 204](../design/alatyr.md), [line 623](../design/alatyr.md), [line 636](../design/alatyr.md)

7. **The import and effect rules diverge from the module table.** `workflow → pipeline` and `write_gate → binding` are needed according to the table, but they do not follow from `adapter → own domain → core`. The extracted `workflow` requires `pipeline`, contrary to the promise of portability with a single core. In addition, the import check will miss file reads through the permitted `pathlib`, and the calls `Provider.read` and `guarded` may perform I/O through the passed functions. `import alatyr.yamlsub` may load the graph through re-exports from the root `__init__.py`. Fix the permitted dependencies, define the rules for effects of callbacks separately, and check the isolated import of `yamlsub` in a clean process. [Line 103](../design/alatyr.md), [line 188](../design/alatyr.md), [line 207](../design/alatyr.md), [line 628](../design/alatyr.md), [line 1138](../design/alatyr.md), [line 1377](../design/alatyr.md)

8. **The edge endpoint check precedes alias resolution.** An edge between two valid aliases is discarded as `no-known-end`. If only one end is given by an alias, the edge may pass the check through the known end and, after resolution, link node kinds that are not allowed. Resolve the exact ids and aliases of both ends first, then check kinds, origin and the admissibility of unknown ends. Create a gap only after the declaration has passed the check. [Line 116](../design/alatyr.md), [line 420](../design/alatyr.md), [line 466](../design/alatyr.md)

9. **Graph visibility depends on the entry point.** `Decided` promises a `View` for every request, but `proposals`, `diff`, `dump` and `html` read the full graph, and `node_state` accepts only `trust`. A closed node may disappear from the card and end up in the JSON of the offline explorer, or affect the status through a hidden link. Make filtering explicit for consumer operations. If full-graph operations are needed, define them as a separate contract and state which inputs allow export in a restricted view. [Line 113](../design/alatyr.md), [line 481](../design/alatyr.md), [line 523](../design/alatyr.md), [line 738](../design/alatyr.md), [line 1187](../design/alatyr.md)

10. **Two filtering rules give different results for `dangling` and `orphans`.** A gap is visible if its edge is visible, and an edge is visible if its gap is visible. An implementation may remove both or keep both. For `orphans`, the `trust: inferred` rule in A.2 will not find the citation after the preliminary `SOURCE` filter. Check the visibility of an unresolved edge by the edge itself and its real endpoint, then add the gap. For orphan rules, define separately how they interact with the `View` threshold, and bring the A.2 example into line. [Line 399](../design/alatyr.md), [line 489](../design/alatyr.md), [line 500](../design/alatyr.md), [line 1550](../design/alatyr.md)

11. **The `as_of` projection breaks the edge-endpoint invariant and does not define how diagnostics are returned.** If the current specification refers to a prior revision of a decision, the projection removes the node of the prior revision and keeps the edge. One engine will lose it under `served`, another will turn it into a dangling reference. The signatures of `history`, `current` and `as_of` also provide no agreed channel for `version-fork` and `version-missing`. Define the representation of a historical reference, and the result or error type for each operation. [Line 500](../design/alatyr.md), [line 1107](../design/alatyr.md), [line 1115](../design/alatyr.md)

12. **The stamp digest maps share one namespace.** The node `spec.md` and the storage location of the material `spec.md` may have different digests, for example the digest of an extracted block and the digest of the whole file. In one `Mapping[str, str]`, one value displaces the other and distorts the state. Separate the maps for nodes and materials. Specify the result when a node or base item digest is missing, and define which edges belong to the base. [Line 715](../design/alatyr.md), [line 738](../design/alatyr.md), [line 744](../design/alatyr.md)

13. **The canonical order of records and the byte format are not fully specified.** Supports that differ only in `span` or `version` have the same sort key. Permuting the input changes the dump or the support selected for a card. Findings with the same sort keys and different messages have the same problem. Even with a matching order, JSON may diverge on Unicode escaping, numbers and the final newline. Define a complete order, a support selection rule and an exact serialization scheme with control bytes. Normalize dates before building keys and comparing declarations, so that `2026-01-01` and `2026-01-01T00:00:00Z` represent the same period. [Line 307](../design/alatyr.md), [line 436](../design/alatyr.md), [line 570](../design/alatyr.md), [line 1187](../design/alatyr.md), [line 1342](../design/alatyr.md)

14. **The YAML grammar and the `condition` sample are incompatible.** `role: {not: [guest]}` contains a nested flow collection, which `Decided` forbids. In addition, the key order in `Parsed` and `emit` diverges under a plain JS `Object` on keys such as `"10"` and `"2"`. For `\uXXXX` and for diagnostics, there are no rules for surrogate pairs or the unit of a column. Rewrite the example in block form and run the working blocks of the document through both loaders. Define an ordered representation of mappings, the permitted Unicode and the exact error coordinates. [Line 125](../design/alatyr.md), [line 539](../design/alatyr.md), [line 1215](../design/alatyr.md), [line 1271](../design/alatyr.md), [line 1306](../design/alatyr.md)

15. **`names_in` does not map normalized text back to the source coordinates.** For a source `e` with a combining accent and an alias `é`, the match after NFC occupies one code point, while in the source it occupies two. Similarly, "longest match first" does not resolve overlaps with different starts. Define half-open intervals in code points of the source text, the mapping of boundaries after NFC, the categories of letters and digits, and the order for resolving overlaps. [Line 457](../design/alatyr.md), [line 466](../design/alatyr.md)

16. **When the branch limit is reached, the acyclicity check can remain incomplete without a gate failure.** For six keys with one named value, there are 729 branches if `unset` and `other` are counted separately, and 64 if equivalent cases are merged. One implementation stops with `too-many-branches`, another reaches the detection of the cycle. A consumer that blocks only on the `cycle` finding will accept an unchecked graph. Define the representation of branches, their order, the rule for counting the limit, and a mandatory failure for a gate that requires proven acyclicity. [Line 118](../design/alatyr.md), [line 546](../design/alatyr.md), [line 560](../design/alatyr.md)

17. **Recognition of fences changes `d1`, but it is not specified byte by byte.** In a block with four backticks, a line of three may close the block in a simple scanner. Then the next supposedly active marker will remove part of the text from the digest, while another scanner keeps it. Define the grammar of opening and closing lines, indentation, EOF handling, id syntax and the preservation of the line break. Pass the same list of permitted ids to `regions`, `replace` and `digest`. [Line 124](../design/alatyr.md), [line 677](../design/alatyr.md), [line 1200](../design/alatyr.md)

18. **Write acceptance does not prove the stated guarantees.** The tests of the first host require only two failures, so they pass even with a hook that forbids all commits. "Changing a file" in the trunk may mean an unstaged change that does not alter the `tree`. Checking the generated block against the render is mandatory under `Decided`, but it is missing from the host acceptance, while the digest ignores the body of the block. Add a successful commit, a change of exactly the verified binding, a change between the verdict and the write, and substitution and deletion of a mandatory generated region. For success, check the created `tree` and the parent. [Line 91](../design/alatyr.md), [line 1364](../design/alatyr.md), [line 1390](../design/alatyr.md), [line 1404](../design/alatyr.md)

19. **The plan requires `include` errors before the implementation, and the corpus format does not describe the calls.** The trunk must cover all compile errors, including an unknown fragment and exceeding the depth, but `include` appears in phase 4. The corpus lists files but does not define the operation, `RunContext`, the sequence of snapshots or the error types. A generic error with `line` and `column` does not describe, for example, `Moved` or a `CompileError` with several findings. Move the `include` checks into its phase, and define a format for scenarios with calls, contexts and the expected errors of each type. [Line 1017](../design/alatyr.md), [line 1342](../design/alatyr.md), [line 1376](../design/alatyr.md), [line 1396](../design/alatyr.md)

### Minor

1. **The textual key of an edge is ambiguous.** The endpoint pairs `("a->b", "c")` and `("a", "b->c")` produce the same fragment `a->b->c`. In the report, two different edges get one `Finding.subject`. Return a structured key, or define a reversible escaping of the separators. [Line 298](../design/alatyr.md), [line 307](../design/alatyr.md)

2. **The document uses the reserved `gap` as a domain kind.** In the table and the plan, azvedi uses `gap` for study entities, but that kind may only be created by the mechanism of unresolved references. The extractor will either receive a refusal or lose a study gap from the order and the blocks. Name the domain kind, for example `study_gap`, and specify where technical gap nodes are needed in the scenario. [Line 149](../design/alatyr.md), [line 324](../design/alatyr.md), [line 402](../design/alatyr.md), [line 1418](../design/alatyr.md)

3. **The complexity estimate does not account for the volume of evidence.** A pipeline with one step and a large log has to find the last suitable record and, for a loop, count the attempts. The cost grows with the log while the number of steps and edges stays the same. State `O(steps + edges)` for the traversal itself over a ready order, and separately account for the handling of requirements and provider records. [Line 642](../design/alatyr.md), [line 839](../design/alatyr.md), [line 853](../design/alatyr.md)

## 4. Codex review, round 3 (2026-12-25, as is)

Third codex run over the revised design (after the D-ALATYR decisions of round 2). Line references point to the design as of commit `0522048`.

### Blocking

1. **By the `Step state` algorithm, a write step becomes `CLOSED` at once, and `may_write` refuses.** An action step has no `closes_by`, so the condition "all requirements are met" is true for an empty list. As soon as the predecessors close, a literal implementation of the algorithm will set the write step to `CLOSED`, although `may_write` allows a write only from `OPEN`. Add an explicit requirement of a non-empty `closes_by` to the `CLOSED` condition. Define the semantics of `closes_by: []` and verify that after the predecessors close, `check`, `next_steps` and `may_write` consistently see the write step as open. [D-WRITE-ALLOW, line 134](../design/alatyr.md) · [Step states, line 953](../design/alatyr.md) · [`may_write` condition, line 1186](../design/alatyr.md)

2. **The workflow rules do not define the first handoff from the example and break the chain after the second write.** In the example `binds: commit` is set on `ci`, but when `develop` closes, the `binds` of `develop` itself is read, and there is no such field there. If it is added to the root, a second failure appears. `develop` releases `C1`, the next writing stage releases `C2`, and checking all ancestors against the current `C2` makes the attestation of `develop` stale. The stage after the second write is blocked by a legitimate change of state. Specify which side of the edge sets the binding, what its absence means, and how the `after` of an ancestor and the `before` of a descendant are matched. Check currency against the current snapshot at the boundary of each stage, and check the handoff history through the linked chain of attestations. In Plan, add the root `develop` from the example and two consecutive writes that change one binding. [D-STAGE-GATE and D-ATTEST, line 136](../design/alatyr.md) · [Example, line 1242](../design/alatyr.md) · [Attestation check, line 1299](../design/alatyr.md) · [Plan, line 1744](../design/alatyr.md)

3. **The schema admits stages that `attest` cannot close.** If the first of two writes changes `x`, the honest receipt of the second already contains the new `before`, but `attest` requires the original snapshot for both. With a shared `before`, even operations on different keys can produce diverging complete `after` maps. Separately, an action step without `writes` is admitted, for which a matching `Written` is not possible at all. Restrict the attested stage to one atomic write, or define the sequence of receipts and a verifiable snapshot for each operation. For actions without a write, define evidence of completion or reject them at workflow compilation. In Plan, specify that the refusal due to `OPEN` belongs to the check step, and add a successful stage attestation with an action. [Step fields, line 944](../design/alatyr.md) · [`attest` rules, line 1212](../design/alatyr.md) · [`Written` form, line 1383](../design/alatyr.md) · [Plan, line 1749](../design/alatyr.md)

4. **`OBSERVED` crosses the stage boundary, including through `repeats`.** With a shared `run`, `session` and binding, the provider of the next stage may return `tests: pass` recorded by the previous stage. It passes the `OBSERVED` policy, and `repeats` checks only the current `run`. What the workflow reads on the edge (attestations only) does not restrict the provider read inside the pipeline. Include the stage instance identifier in the scope of `OBSERVED`, or require the workflow to create a separate stage-local run. Define the scope of an independent repeated result, and verify both records under one binding. [D-COMPOSITION, line 133](../design/alatyr.md) · [D-EVIDENCE-POLICY and D-OBSERVED-SCOPE, line 139](../design/alatyr.md) · [Policy and `repeats`, line 1023](../design/alatyr.md) · [Call from workflow, line 1296](../design/alatyr.md)

### Major

1. **The adapters leave a workflow bypass on the host's public write path.** A runner that has access to the ordinary `pipeline.write_gate` and to the write operation can perform a pipeline write permitted by that gate from a stage with a `BLOCKED` predecessor. In addition, `perform` receives a separately constructed verdict and an arbitrary callback. The permission for one `write` does not bind the callback to that name. Pin the choice of gate and operation to a trusted host dispatcher. Verify the public write path when a stage is blocked, and the refusal when the operation is substituted. The direct-call test of the workflow adapter does not cover these scenarios. [Routing, line 1309](../design/alatyr.md) · [Adapter signatures, line 1437](../design/alatyr.md) · [Plan, line 1766](../design/alatyr.md)

2. **Between `gate` and `perform`, the revocation of permission goes unnoticed.** After a `pass`, an independent provider publishes a later `fail` for the same binding. Under D-EVIDENCE-ORDER the new result cancels the old one, but `perform` checks only the sources of the bindings and accepts the stored verdict. Define the validity period of the permission and bind it to the version of the evidence and attestation logs, or obtain a fresh verdict from the trusted dispatcher before writing. In Plan, add a change of result with unchanged bindings. [D-EVIDENCE-ORDER and D-SNAPSHOT, line 112](../design/alatyr.md) · [`perform`, line 1440](../design/alatyr.md) · [Plan, line 1761](../design/alatyr.md)

3. **A state the stage did not produce can get into `Attestation.after`.** `attest` checks that a suitable receipt exists for each action, then applies the `after` of all passed `Written`, including extra ones. Even a correct receipt may point to another stage's commit. If, after a successful CAS, `HEAD` moved once more, a re-read will write the second commit into `Written.after`, although `result` contains the first. Accept only receipts of declared operations, and verify that they belong to the stage and the snapshot. For mutable keys, form `after` from the result of the operation itself, and check a separate concurrent change separately. Add both cases to Plan. [Receipt check, line 1216](../design/alatyr.md) · [Reading `after`, line 1383](../design/alatyr.md) · [Git CAS, line 1414](../design/alatyr.md) · [Plan, line 1765](../design/alatyr.md)

4. **An attestation can close a stage of another workflow.** Two workflows with the same `stage`, one pipeline and a shared binding will accept one record from a shared store. The record does not contain the identity of the workflow, and the stored `scope` is not checked on read. Include the workflow identity and the required execution scope in the matching contract. Also define where the `id` and `digest` of the inline pipeline come from, since the example specifies only `steps`. Verify an attestation from another workflow when the other fields match. [`Attestation` fields, line 1170](../design/alatyr.md) · [Inline example, line 1248](../design/alatyr.md) · [Matching rules, line 1299](../design/alatyr.md) · [Plan, line 1747](../design/alatyr.md)

5. **The first host may record a tree on which the tests were not run.** The example binds `tests` and `checks` to the index, but says only to run the project runner. If the staged file is broken and the fix remains in the working copy, the runner may check the fixed copy and record `pass` for the broken staged tree. CAS then commits exactly that tree. Describe how the host runs the checks on the index snapshot, and add an acceptance test with opposite test results on the staged and unstaged versions. [First host actions, line 1837](../design/alatyr.md) · [`tree` value, line 1869](../design/alatyr.md) · [Host acceptance, line 1767](../design/alatyr.md)

6. **After the loop is exhausted, a write can be allowed without `resume`.** The last `fail` spends the limit on `x1`. On the new `x2`, valid `pass` results close the whole span, because `CLOSED` takes priority over `EXHAUSTED`, and only `x1` was spent. `may_write` will allow the write, although `next_steps` will still return a `Handoff`. Define whether exhaustion forbids closing on a new binding before an authorized `resume`. Fix the agreed result of both calls, and verify "new binding + pass without `resume`". [D-LOOP-STOP, line 138](../design/alatyr.md) · [State priority, line 967](../design/alatyr.md) · [Exhaustion and `resume`, line 1007](../design/alatyr.md) · [Plan, line 1687](../design/alatyr.md)

7. **For the loop budget, it is not defined which refusal counts as an attempt.** Two requirements may have the same `name` and different `kind` or `binds`, so `on` by name is ambiguous. For historical failures the match of `run` is stated explicitly, but there are no rules for `issuer`, `kind`, `session` and the user's `outcome`. For example, a record from an unsuitable reviewer may spend a round, although `judge` ignores it. Make `on` an unambiguous reference to a requirement, and define the selection of attempts by the same filters as `judge`, with the historical binding value. Separately define the deduplication and the moment a `resume` is credited, so that repeating one record does not increase the limit. [`judge` rules, line 747](../design/alatyr.md) · [Attempt counting and `resume`, line 989](../design/alatyr.md) · [Compile errors, line 1196](../design/alatyr.md)

8. **The `acyclic` and `order` gates can pass a component that D-BRANCHES requires to be treated as unchecked.** A component with nine binary keys gives 512 branches in the merged graph. A specific `View(when=…)` may leave an acyclic subgraph. Under the "`served` first" rule, `order` will accept it, but under D-BRANCHES it must refuse. Specify whether the budget applies before the `when` filter, and which call enforces the mandatory gate refusal. Separate structured errors for a real cycle from `too-many-branches`, and verify the specific `View` and the gate itself. [D-BRANCHES, line 153](../design/alatyr.md) · [Filtering and `order`, line 566](../design/alatyr.md) · [Branch budget, line 628](../design/alatyr.md) · [Plan, line 1715](../design/alatyr.md)

9. **In example A.2, the gate passes broken links from prose.** Such citations have origin `INFERRED`, but the threshold is lowered only for `orphans`. `dangling` with `SOURCE` will not see the unresolved link, although the host declares it a reason for refusal. Set a separate `View(trust=INFERRED)` and a set of relations for the citation check. In host acceptance, verify that a broken prose link actually blocks the checked operation. [A.2 gates, line 1905](../design/alatyr.md) · [A.2 threshold, line 1913](../design/alatyr.md) · [Host plan, line 1767](../design/alatyr.md)

10. **`View` is applied inconsistently in the public API.** D-VIEW-ALL describes the safe default value, but the tables require `view` for most queries and reports. `versioning.history`, `current` and `as_of` do not accept it at all. So `history` may return a private revision or report a hidden fork. For `node_state` it is also not defined what happens when a hidden id is requested. Specify uniform signatures and results for a hidden subject, and apply the filter before analysing revisions and state. For `diff`, separately pin the visibility transitions: `public → private` after independent filtering looks like `removed`, while the current wording allows a reading in which this is forbidden. [D-VIEW-ALL, line 146](../design/alatyr.md) · [Queries and `diff`, line 580](../design/alatyr.md) · [`node_state`, line 862](../design/alatyr.md) · [Versioning API, line 1347](../design/alatyr.md) · [Plan, line 1717](../design/alatyr.md)

11. **The creation and visibility of a gap diverge from the `build` rules.** Any unknown end is allowed, but `served` and `dangling` are described for an edge that points *to* a gap. For `unknown cites known`, the gap is in `source`, and a literal implementation may leave a visible edge without a visible start. In addition, `build` creates the gap before the merge. Two edges to one unknown end with conflicting `attrs` may be rejected after the gap has been created. Define the rule through incidence to either end, and materialize gaps after the conflicting keys are discarded. Verify both orientations and the absence of an orphan gap in `Build.graph`. [`edge-conflict` criterion, line 361](../design/alatyr.md) · [`build` order, line 476](../design/alatyr.md) · [`served` and `dangling`, line 566](../design/alatyr.md)

12. **The place of refusal for an ambiguous alias is not consistent.** D-REGISTRY sets rejection, while the body sets a registry load error. The public `build`, however, accepts a `Registry` directly. With two owners of one NFC alias, one implementation may reject the whole registry, another only the referencing edge. Define a single validation point for the direct API and the loader, the error type, and the behaviour of `names_in` for the same input. Record in Plan the exact call on which refusal is expected. [D-REGISTRY, line 122](../design/alatyr.md) · [`build` signature, line 459](../design/alatyr.md) · [Registry rule, line 519](../design/alatyr.md) · [Plan, line 1724](../design/alatyr.md)

13. **The edge key has two representations, and date normalization covers only loading.** D-EDGE-TEXT requires an array also for `Finding.subject`, while the field type is `str`. The JSON representation of `Clause` is also undefined. Python may return a string with an array, JS the array itself, and even the sorting of findings will differ. For direct `build` there is a separate divergence: `…+01:00` is admitted in Determinism but absent from the Data model, and normalization "at load" does not cover `Node` and `Edge` from the extractor. Pin the wire type of subject, the form of the condition, and absent dates. Apply one grammar and one normalization at the input of `build` and of all inputs that accept `View.at`. [D-CANONICAL-BYTES, line 150](../design/alatyr.md) · [D-EDGE-TEXT, line 158](../design/alatyr.md) · [`Finding` and key, line 342](../design/alatyr.md) · [Date normalization, line 673](../design/alatyr.md)

14. **The stamp basis depends on an unrecorded `View` and loses some edges.** A stamp made with a private scope will give `basis-changed` when read with `View()` and no change to the graph. In the other direction, adding a second visible edge with the same relation, direction and node collapses into the same record, although the description promises to account for each edge. Record the review scope in the stamp, or require a verifiable identical `View`. Specify whether the basis tracks neighbours or edge keys, and verify a change of view and the addition of a parallel edge. [D-STAMP-DIGESTS, line 149](../design/alatyr.md) · [Stamp fields, line 838](../design/alatyr.md) · [Basis comparison, line 862](../design/alatyr.md)

15. **The signature of `replace` and the body boundaries do not allow a uniform check of the result.** D-FENCES requires `allowed`, but the public signature of `replace` does not accept it. When replacing the allowed region `A` in a file with region `B`, the function does not know whether `B` is allowed. A body `abc` without a trailing LF, inserted "as is", may stick to the end marker. Fix `replace(..., *, allowed)`, the rules for an empty body and for a line without LF, and the code and position of the error. For `region-missing`, also set the value of `line`, since there is no corresponding line in the document. [D-FENCES and D-BODY-FENCE, line 154](../design/alatyr.md) · [Error codes, line 811](../design/alatyr.md) · [Public signature, line 1490](../design/alatyr.md) · [Plan, line 1733](../design/alatyr.md)

16. **The fence scanner diverges from the stated CommonMark and may exclude hand-written text from the digest.** CommonMark recognises a fence inside a list item opened by the line `` - ``` ``. The described scanner does not recognise this line as a fence opening, but it does recognise nested lines with allowed markers and cuts out the example text. Define the behaviour for CommonMark containers, or explicitly restrict the input grammar and refuse unsupported nesting. Add fences inside a list and inside a quote to the corpus. [D-FENCES, line 154](../design/alatyr.md) · [Digest algorithm, line 801](../design/alatyr.md) · [Plan, line 1735](../design/alatyr.md)

17. **The layer rules and the criterion for checking them give different answers.** D-LAYERS allows only `adapter → its domain → core`, while D-IMPORTS and the table require `workflow → pipeline` and imports of `binding` from usage adapters. At the same time, a test with the listed prohibitions will miss direct I/O through `io.open` or `urllib.request`, and checks of imports alone do not guarantee isolation of the core. Make the full table of permitted dependencies normative, describe the boundary of permitted APIs in the pure layers, and add negative tests for qualified and renamed I/O calls. [D-LAYERS, line 109](../design/alatyr.md) · [D-IMPORTS, line 144](../design/alatyr.md) · [Table and isolation test, line 228](../design/alatyr.md) · [Plan, line 1697](../design/alatyr.md)

18. **The shared corpus cannot express some of the admissible results and refusals.** `yamlsub.typed` returns a `float`, for example `0.125`, while `expect.value` uses canonical JSON with integers. For `seq`, the range check after JS parsing will not reject the fractional token `1.0000000000000001`, already rounded to `1`. The error catalogue lacks, among others, `CycleError` and `PipelineDefect`, and the workflow returns `wrong-pipeline`, which is not in the declared set `Missing.reason`. Define a portable representation of float, a lexical check of `seq` before numeric conversion, and a complete schema of refusals. For `SubsetError`, define the fields and the position when a required key is missing and `parsed.where(path)` cannot be called. Add exact expectations to the corpus. [Canonical JSON, line 667](../design/alatyr.md) · [`seq` rules, line 753](../design/alatyr.md) · [`PipelineDefect`, line 978](../design/alatyr.md) · [Workflow reasons, line 1299](../design/alatyr.md) · [YAML typing, line 1532](../design/alatyr.md) · [Corpus format, line 1642](../design/alatyr.md)

19. **The mandatory YAML example for `include` is syntactically incomplete.** Separate `…` lines stand at the level of mapping keys. A strict loader must reject this block, while D-YAML-UNICODE requires every YAML example to be in the corpus. Replace the abbreviations with full steps, and run the published example itself through `parse` and `pipeline.load` in the composition phase. [D-YAML-UNICODE, line 151](../design/alatyr.md) · [`include` example, line 1073](../design/alatyr.md) · [Example requirement, line 1623](../design/alatyr.md) · [Plan, line 1738](../design/alatyr.md)

20. **The Unicode contract is bypassed in direct value passing and diverges between the two alias search methods.** A direct `Node` with a lone surrogate bypasses the YAML check. When encoding to UTF-8, Python may refuse, while JS substitutes U+FFFD. In addition, full NFC normalization will match `가` with `가`, while normalizing each described segment separately will not. Check Unicode scalar values on the public inputs of the core, and define a single normalization of aliases with a mapping of positions back to the source text. Add a direct declaration and a Hangul example to the corpus. [`build` input, line 459](../design/alatyr.md) · [Alias normalization, line 519](../design/alatyr.md) · [Canonical JSON, line 667](../design/alatyr.md) · [Unicode check in YAML, line 1615](../design/alatyr.md)

21. **Embedding JSON in the explorer does not define safe HTML encoding.** With direct insertion of canonical JSON into a `script` block, the string `</script>` in `Node.label` ends the block, and the standalone explorer stops reading the graph. Define an HTML-safe way of embedding, separate from the bytes of the canonical dump. In acceptance, open a file with such a label and verify that the explorer shows the original value. [JSON escaping rules, line 667](../design/alatyr.md) · [Explorer, line 1478](../design/alatyr.md) · [Plan, line 1725](../design/alatyr.md)

### Minor

1. **The old key set remains in the `GitSource` description.** D-BINDING lists `tree` and `commit`, while D-WRITE-OP, the signature and Plan also use `change`. An implementation following the first line will leave the review in A.1 without the required binding. Synchronise the lists and refer to the full `GitSource` contract. [D-BINDING, line 127](../design/alatyr.md) · [D-WRITE-OP, line 135](../design/alatyr.md) · [`GitSource.kinds`, line 1409](../design/alatyr.md)

2. **The loop render omits `on`.** With several requirements, it is `on` that determines which refusal spends an attempt, but the list of render fields does not include it. Add the field to the render, and check it in phase 1 on a loop with several requirements. [Loop contract, line 991](../design/alatyr.md) · [Render contract, line 1475](../design/alatyr.md) · [Plan, line 1665](../design/alatyr.md)

3. **`report.card` promises both every support and only the first.** With two supports of different origin, the body of the Data model promises to show both, while D-CANONICAL-BYTES and the report table show only the first. Reconcile the description and add an example with mixed provenance. [D-CANONICAL-BYTES, line 150](../design/alatyr.md) · [Supports description, line 364](../design/alatyr.md) · [Card format, line 1477](../design/alatyr.md)

4. **The `malformed marker` criterion admits two opposite expectations.** Plan requires an error for a malformed marker, but a similar line under D-FENCES is ordinary text. For a marker line with trailing excess, tests may require either refusal or successful processing. Name in the criterion the specific structural errors of recognised markers, and separately verify that a similar line is kept in the digest. [D-FENCES, line 154](../design/alatyr.md) · [Plan, line 1733](../design/alatyr.md)

---

## 5. Opus 5.5 review (2026-12-25, as is)

Subject: commit `d26fadb`. Reviewer: a separate Claude session on `claude-opus-5-5`, without the earlier findings.

**Scope:** I read the whole file (2092 lines) at HEAD. The working copy is identical to HEAD. I did not open `docs/reviews/` and changed nothing in the repository. Line numbers below are HEAD line numbers.

---

### Blocking

#### 1. A downstream stage that is open again can write on a value its upstream never attested

The "handed on" rule keeps an upstream stage `CLOSED` whatever the current snapshot is. A stage is `OPEN` when its upstream is `CLOSED`, so a stale downstream stage reopens and may write on any head.

- § The `workflow` domain, l.1375–1376: "a stage is `CLOSED` when its attestation links and is either handed on or, when the stage has `binds`, its `after` value of that key equals the context's current value."
- l.1343: "`OPEN` … every upstream stage is CLOSED, its own attestation does not hold".
- l.1389–1390: "It refuses unless the stage is `OPEN`, then answers with the stage pipeline's `may_write`."
- l.1381–1382: "A head moved outside the workflow makes the newest attestation stale, and only its stage runs again."

**Scenario:**
1. `develop` writes C1, `ci` attests C1, and `release` writes C2 (attestation before C1, after C2).
2. Someone commits C3 outside the workflow.
3. `ci` is still `CLOSED`, because `release`'s attestation links to it. `release` is `OPEN`, because C2 ≠ C3.
4. `workflow.may_write(release, …)` at head C3 is allowed if the release pipeline's own checks pass at C3. Release tags or publishes C3, which CI never ran.

After that, `release`'s new attestation (before C3) no longer links. So `ci` loses "handed on" and goes `OPEN`, and `release` becomes `BLOCKED`. The claim at l.1382 is therefore false, and the write has already gone out.

**Fix:** For `may_write` and `attest`, require each upstream attestation's `after[binds]` to equal the context's current value of the stage's `binds`. "Handed on" may keep an upstream `CLOSED` for display, but must never open a downstream write.

#### 2. A new run resets spent values and exhaustion, against "only a resume lifts it"

Loop attempts are counted per run, while `INDEPENDENT` evidence counts across runs. So starting a new run lifts exhaustion and un-spends a failed value.

- D-ALATYR-LOOP, l.118: "a new round needs a changed binding."
- D-ALATYR-EXHAUST-HOLD, l.167: "While a loop is exhausted and not resumed, no step of its span is `CLOSED` at any binding value … Only a `resume` lifts it."
- l.1056: "Failures in other runs or stages … spend nothing."
- l.1084: "`INDEPENDENT` evidence counts across runs at the same binding value."
- Plan l.1820: "failures in an earlier run spend nothing".

**Scenario A (exhaustion bypassed):**
1. In the A.1 pipeline, run r1 fails the review at V1 and at V2, so the loop is exhausted and a `Handoff` goes to the owner.
2. The host starts run r2, for example on the next `git commit` invocation. Attempts drop to 0 and nothing is exhausted.
3. A pass at V3 closes `review`, and `git.commit` is allowed with no `resume`.

**Scenario B (spent value laundered):**
1. In r1, the review records `fail` at V and then a later `pass` at V. V is spent, so the span is reopened.
2. In r2 nothing has changed. V is not spent in r2, and the latest `INDEPENDENT` record at V is the `pass`, so `review` is `CLOSED` and the write is allowed on exactly the value that failed.

If a host makes each commit attempt a run, the loop never exhausts at all.

**Fix:** Pick one rule and state it in both places:
- either count attempts and resumes across runs (filtering only by stage), or
- state that a run is the unit an exhaustion holds for, and rewrite EXHAUST-HOLD and D-ALATYR-LOOP to say a new run starts fresh.

Either way, pin in the A.1 host what a run is.

---

### Major

#### 3. A root stage can never write again once it is `CLOSED`, so a fix after a CI failure needs an ungated write

- l.140: "the stage must be `OPEN`".
- l.1375–1376: a stage is `CLOSED` when its `after` value "equals the context's current value".

**Scenario:**
1. `develop` writes C1 and attests, so `develop` is `CLOSED` (head = C1).
2. CI fails on C1, so `ci` is `OPEN` with no attestation. The developer stages a fix.
3. `workflow.may_write(develop, git.commit)` refuses, because `develop` is not `OPEN`.
4. The only way to reopen `develop` is to move the head outside the workflow, which is exactly the ungated write the workflow exists to prevent.

**Fix:** Define how a stage re-enters `OPEN` for a new round: for example, while a downstream stage has no linking attestation, or through an explicit stage-level loop or resume. Add an acceptance line for "fix after a CI failure".

#### 4. A root stage without `binds` that does not write deadlocks a downstream stage that writes

- l.1376: "or, when the stage has `binds`, its `after` value of that key equals the context's current value."
- l.1402–1403: the compile errors refuse only "a stage with predecessors and no `binds`, a root stage whose pipeline writes and has no `binds`."

**Scenario:**
1. Root `plan` has no action step and no `binds`. Stage `ship` has `after: [plan]`, `binds: commit`, and a write.
2. `plan` attests. It links, but it is `CLOSED` only if it is handed on.
3. `ship` is `BLOCKED` until `plan` is `CLOSED`, so `workflow.may_write(ship, …)` refuses.
4. `ship` can only be attested after its write, so `plan` is never handed on. The workflow deadlocks.

**Fix:** Either require `binds` on every stage, or make a root stage without `binds` `CLOSED` once its attestation matches.

#### 5. The provider contract lets a host filter records, which silently breaks loop counting; the resume record is underspecified

- l.756–757: `def read(self, name: str, context: Context) -> tuple[Evidence, ...]`. Nothing says the provider must return records at every binding value, and in every run and scope.
- l.1053–1055: attempts are counted over every "binding value of the `on` requirement's kind at which a matching record has an outcome other than `on`'s `outcome`".
- l.1069–1073: the `resume` record has no stated binding, and its provider is one "the host's provider for `loop:<step id>`".
- l.770–771: "If a requirement names evidence with no provider, the call raises `ProviderMissing`." A resume is not a requirement.

**Scenario A:** A host provider returns only records at `context.bindings` (a natural optimisation, since the context is passed in). Earlier failing values vanish, so attempts never exceed 1 and the loop never exhausts.

**Scenario B:** No provider for `loop:review`. One twin raises `ProviderMissing`, and the other counts zero resumes.

**Fix:**
- State that `read` returns every record of the name, unfiltered by binding or scope.
- Define the resume record's binding (ignored, or any value).
- State whether a missing `loop:<id>` provider raises or means zero resumes.

#### 6. A context that lacks a bound kind is undefined, and no error covers it

- l.782–783: a record must be "bound to its binding kind at the context's current value of that kind".
- l.1475: `context(sources, *, scope)`: "one snapshot from every source". It holds only the kinds the sources own.
- `CallRefused` reasons, l.1772: "`scope-missing` … `stage-mismatch` … `stage-open` … `written-missing` … `stage-writes`". There is no binding-missing reason.
- The same gap exists for a stage's `binds` key in the chain comparison (l.1373, l.1376).

**Scenario:** The publish-flow requirement binds `content`, and the host passes a `GitSource` (which owns `commit`, `tree` and `change`) to `write_gate.write`. One twin raises a `KeyError` or `TypeError`, another reports `stale-binding`, and a third compares against `""`. The corpus expectations diverge.

**Fix:** Add `CallRefused` reason `binding-missing`, naming the kind, raised when a requirement's `binds` (or a stage's `binds`) is absent from `context.bindings`.

#### 7. The pipeline digest that attestations are matched on has no defined input

- l.1239–1240: "SHA-256 over its compiled form in canonical JSON … so two declarations that compile to the same steps share a digest."
- l.141: "A workflow counts an attestation only if its pipeline, digest, stage and issuer match."
- l.1230: `pipeline: str  # the pipeline's id`, but the inline stage at l.1316–1323 has no `id`.

Nothing defines:
- the compiled form's fields (are `instructions`, `role`, fragment provenance and render data in it?);
- the form of the expanded includes;
- the digest's prefix (`d1:` as in l.823, or bare hex).

**Scenario:** A JS runner attests stage `ci`, and the Python workflow computes a different digest for the same YAML. The attestation never matches and the stage stays `OPEN` forever. For an inline pipeline, the two twins invent different ids.

**Fix:** Specify the compiled form as a canonical JSON schema with a corpus case giving a reference digest, and define the id of an inline pipeline (for example, the stage id).

#### 8. The corpus has no defined JSON encoding for the values it compares

- l.161 and l.1759: "`expect` is `{"value": …}` in canonical JSON". No mapping from the dataclasses and enums to JSON is given.
- l.377: the edge key is "the canonical JSON array `[relation, source, target, condition, valid_from, valid_to]`", but the encoding of `condition` (objects or arrays, `op` spelling) is open.
- l.1586: the dump is "jsonl, keys and records sorted", with no record shape and no sort key.
- `Judgement` (l.760), `Pipeline`, `Workflow`, `Diff`, `Region` and `Attestation` fixtures are never defined.
- l.1754–1755: "evidence, stamps and expectations are JSON", but no JSON form of `Evidence` is defined (is `binding` nested or flat?).

**Scenario:** Python emits `Origin` as `3` and JS as `"source"`, or `condition` as `[["goal","in",["exam"]]]` versus `[{"key":…}]`. The byte-identical dump and edge keys differ, and every corpus case fails.

**Fix:** Add one "JSON form" table: each type, its fields, its enum encoding, and the dump's record kinds and sort key. This is the single owner the corpus reads.

#### 9. When several faults apply, which one is reported is undefined, but the corpus compares fields

- l.853: "Each of the following raises `RegionError` with its code, line and id". There is no precedence between an unpaired marker, a nested one, a repeated id, `not-allowed` and `region-body`.
- l.1479: `guarded` "raises Moved if any kind differs". `Moved` has one `kind`.
- l.1201: `missing: tuple[Missing, ...]`, in no stated order.
- l.154: "Findings sort by severity, code, …". It does not say whether severity sorts by rank (error < warning < info) or by its string value ("error" < "info" < "warning").

**Scenario:** A document has `region-not-allowed` at line 10 and `region-unpaired` at line 50. Python reports line 10 from a single scan, while JS validates pairing first and reports line 50. The `{"error": {...}}` expectation fails in one twin.

**Fix:**
- Report the fault on the earliest line, with a fixed code order within a line.
- `Moved` names the first differing kind in code-point order.
- `missing` comes in pipeline order, then requirement order.
- Severity sorts by rank.

#### 10. The typed-error table is not the single owner it claims to be

l.1761–1762 says: "This table is their single owner … a section that raises one names it". Errors are raised elsewhere with no entry:
- l.826–827: `digest` raises `ValueError`, and no error is given for invalid UTF-8 in a text part.
- l.1476: in `context`, "a binding kind two sources own is an error".
- l.1483–1484: `guarded` "raises before writing" for a kind no source owns.
- l.592: a `View.trust` below `COMPUTED` "is refused".
- l.659–661: `order`/`path`/`blocking` refuse `ALL`, and l.676 says `order` refuses a graph with too many branches. `CycleError` has only a `cycle` field.
- l.1441–1442: "A revision the tuple does not hold is an error".
- `check` on an unknown step, and `pairs()` refusing a non-string.
- l.147: the per-node stamp `seq` conflict raises `EvidenceConflict`, whose fields are `name, seq` (a stamp has no name), while the table lists `node_state` as raising only `DigestMissing`.
- `attest` on an action step without `writes` (l.1278) has no `CallRefused` reason. `stage-writes` covers only "several action steps".

**Scenario:** The corpus cannot state `{"error": {"type": …}}` for any of these, and the twins pick different types (`ValueError` vs `RangeError`).

**Fix:** Add a row for each, with a type and fields, or a reason under an existing type.

#### 11. The values that form a branch differ between two sentences, which moves the 256-branch limit

- l.157: "A key's branch values are each value its clauses name".
- l.664: "every value the relation's clauses name".
- l.674: "branches are enumerated only inside each cyclic component, and only over the keys its edges use."

**Scenario:** Across the whole relation, key `goal` names 9 values, but a cyclic component's edges name only `goal in [exam]`.
- Taking values relation-wide gives 10 branch values per key, so four such keys give 10⁴ branches: `too-many-branches`, and the gate fails.
- Taking values per component gives 2⁴ = 16 branches, and the graph passes.

**Fix:** State that a key's values are those named by the component's edges.

#### 12. The Unicode version comes from the interpreter, so "the corpus pins it" cannot hold across the supported Pythons

- l.156: "The corpus pins the Unicode version".
- l.571–572: "Python and JS must normalise and classify by the same version; a mismatch is a known risk the corpus detects."
- l.1750–1751: "a case one of them fails is a defect, never a documented difference."
- l.1743: the floor is 3.11.

`unicodedata` is Unicode 14.0 on 3.11, 15.0 on 3.12 and 15.1 on 3.13, and the standard library cannot select a version.

**Scenario:** A letter assigned in 15.0 is `Cn` on 3.11 (so a word boundary) and `Lo` on 3.12. `names_in` finds a mention on one interpreter and not on the other. NFC reordering around a newly assigned combining mark also changes `d1` digests.

**Fix:** Either pin a CPython minor version for conformance, or restrict the corpus and the guarantees to characters assigned in the pinned version. Then document that results outside that repertoire may differ by interpreter.

#### 13. The `yamlsub` comment rule, as written, removes Markdown headings from block scalars

- l.1632: "`#` starts a comment at the start of a line or after whitespace, outside quotes."
- l.1646: "Every file in the subset is valid YAML, so an editor and a full YAML parser read its structure the same way."
- l.991: `instructions` is Markdown.

**Scenario:** `instructions: |` followed by a line `## Steps`. A loader built to l.1632 drops that line as a comment, while YAML keeps it as content. The rendered prose loses its headings, and the dev-only full-parser comparison fails.

**Fix:** Write "outside quotes and block scalars".

#### 14. `emit` can write text that `parse` refuses or reads differently, and its quoting rule is unspecified

- l.1719–1721: "`|` for a multi-line string that ends with one line break … quotes only where a plain scalar would not read back as the same string."
- l.1627: explicit indentation indicators are refused.
- l.1723: "`parse(emit(v)).value == v` holds for every value in the corpus".

**Scenario:** `v = "    code\nnext\n"`, a Markdown indented code block on the first line. `emit` writes it as `|`, YAML detects the indentation from the first line, and `next` falls outside the scalar, which is a parse error. Writing it as `|2` would need an indicator the subset refuses.

A string holding `\r` or another C0 control in a `|` block also changes value. With the comment rule of finding 13, a line starting with `#` is lost. "Would not read back" has no grammar, so the two twins' "canonical" text differs byte for byte.

**Fix:** Use `|` only when the first non-empty line has no leading space and the string has no C0 control other than `\n` and `\t`; otherwise use double quotes. Give the exact plain-scalar grammar and the quoting decision as a rule.

#### 15. `regions` and `replace` never define what a line is

- l.1599–1600: `regions(text, …)` and `replace(text, …)` work "with the fence and marker rules of § Digest". Only `digest` normalises line breaks (l.828), and only `yamlsub` defines line breaks (l.1726).
- The rules say a marker is "a whole line … and nothing else" (l.850–851).

**Scenario A:** A CRLF document. Each marker line ends in `\r`, so `regions` finds no region and the host reports `region-missing`, while `digest` (after normalising) removes the region.

**Scenario B:** A document containing U+2028. Python's `str.splitlines()` splits there and JS's `split("\n")` does not, so the `line` in `RegionError` differs between the twins.

**Fix:**
- State that `regions` and `replace` split on `\n` only, after the same CRLF/CR→LF normalisation as `digest`.
- State that lines count from 1.
- State whether `replace` keeps the original line breaks.

#### 16. The `versioning` calls take no view, contrary to D-ALATYR-VIEW-ALL, and leak hidden editions

- l.150: "Every call that reads a graph takes a `view`".
- l.1432–1436: `history(graph, node, scheme)`, `current(graph, node, scheme, *, as_of)` and `as_of(graph, scheme, revision)` take no view.

**Scenario:** An edition in scope `internal` supersedes a public one. `history(graph, public_id, scheme)` returns the internal edition's id to an MCP client whose view serves only the public scope.

**Fix:** Add `view` to all three calls (applied before traversal, as elsewhere), or require `served(graph, view)` as their input and say so in D-ALATYR-VIEW-ALL.

#### 17. Registry resolution is undefined when an entity has no declared node, and ambiguity is checked on the wrong form

- l.126: "Build resolves an edge end that is not a node id by an **exact** alias match."
- l.534: "the id itself included implicitly".
- l.552: "one alias of two entities — is a registry error at load".
- l.549: aliases match "after NFC normalisation".
- l.1766: `CompileError` is raised by "loading a `Registry`", but no loader exists. `Registry` is a bare dataclass (l.537).

**Scenario A:** Entity `D7` (kind `decision`) has no `Node` declared. An edge citing alias "Decision 7" resolves to `D7`. Is that end known (kind from `Entity.kind`) or a gap? Twins and implementers will differ, and so will the kind check.

**Scenario B:** Aliases `é` (U+00E9) and `é` (`e` + U+0301) on two entities are distinct at load but equal at match, so "a tie cannot occur" (l.570) is false.

**Fix:**
- State that an entity id must be a declared node (otherwise the end is a gap), and that the node's kind wins.
- Check ambiguity on NFC forms, including the implicit id aliases.
- Name where the check runs (`build`, or a `registry.load`).

#### 18. No call builds a stamp's basis, so every consumer re-implements `node_state`'s rule

- l.887: `basis: tuple[BasisEntry, ...]`.
- l.917: "The basis is every edge the view serves over the stamp's `over`, unresolved edges included."
- l.907–910 offer only `node_state`, `stamp_value` and `load_stamp`. A `Stamp` records no view.

**Scenario A:** A consumer builds the basis under `View(trust=INFERRED)` and later asks `node_state` with the default view. The `INFERRED` neighbours drop out, and the node is falsely `basis-changed`.

**Scenario B:** Two served edges `r(a,b)` with different `valid_*` periods give two entries with one `(relation, direction, node)` key. The "map" at l.927 is then ill-defined.

**Fix:** Add `basis(graph, node, over, *, nodes, view) -> tuple[BasisEntry, ...]` and use it in `node_state`. Collapse entries by key (they share one node digest), and record or require the view.

#### 19. The action step stays `OPEN` after a write that leaves its bindings as they were, so an unattended runner repeats the write

- Plan l.1828: "an action step whose predecessors are `CLOSED` … stays `OPEN` after its write".
- l.1248: "`next_steps` returns a `Ready` for every `OPEN` step".
- l.1251–1252: "An unattended runner picks the next step itself from `next_steps` … and re-asks alatyr after each step".

**Scenario:** In publish-flow (l.970–975), publishing does not change `content`. After `publish`, `next_steps` still returns `Ready(publish)` and `may_write(publish)` is still allowed, so the runner publishes again on every iteration. Git avoids this only because the commit moves `change`.

**Fix:** This does not reopen D-ALATYR-ACTION-OPEN. State the runner's stop condition, for example the host's `Written` record, or let `next_steps` take the writes already done. Add an example or acceptance line for a write that leaves its bound value unchanged.

---

### Minor

#### 20. Two contradictory date grammars, and no stated point of normalisation

- l.381–382: "A date is written as `YYYY-MM-DD` or `YYYY-MM-DDThh:mm:ssZ`".
- l.709: "an offset `±HH:MM` converts to UTC".

"Normalise at load" (l.707) leaves `Node` and `Edge` values built in code unnormalised. Python 3.11's `fromisoformat` accepts forms that JS `Date.parse` does not (week dates, the basic format), and vice versa.

**Scenario:** `2026-01-01T01:00:00+01:00` is refused by one implementer and becomes `2026-01-01T00:00:00Z` for the other.

**Fix:** Give one regex for the accepted forms, and say that `build` and `View` normalise them (or raise).

#### 21. Plan gaps, including one dependency on a later phase

- Phase 3, l.1869–1870: "an indented marker line is text and stays in the digest". `digest` arrives only in phase 6 (l.1902).
- None of the following has an acceptance line in any phase:
  - the build rejections `node-conflict`, `edge-conflict`, `no-known-end` and `proposed-unknown-node`;
  - an `INFERRED` support with no quote, and an origin the relation refuses;
  - `valid_from ≥ valid_to`;
  - `CycleError` from `order` (phase 1 ships `order` and `cycles`, l.1791);
  - `ProviderMissing`;
  - the per-node stamp `seq`;
  - a gap entering the basis with an empty digest (l.918);
  - "two declarations that compile to the same steps share a digest" (l.1240).

**Fix:** Move the digest clause to phase 6, and add these lines to phases 1, 6 and 7.

#### 22. "Agrees with CommonMark on every line it recognises" is false for an indented closing fence

- l.843–845: the fence "closes on a line that starts with the same character … the scanner agrees with CommonMark on every line it recognises".

**Scenario:** A fence opens at column 1, and its closing fence is indented 2 spaces. CommonMark closes it, while the scanner keeps it open to the end of the document. Every later marker is text, and `regions` reports `region-missing` for a region a reader sees rendered.

**Fix:** Add this case to the "Not supported" sentence, or accept closings indented up to 3 spaces.

#### 23. `digest` applies the Markdown region and fence rules to every text part

- l.828–830: "A text part … Each generated region whose id is in `allowed` is replaced". `Part` has only a `text` flag (l.821).

**Scenario:** A Python test fixture holding an unpaired marker line, digested as review material, raises `RegionError` instead of producing a digest.

**Fix:** Add a `markdown: bool` (or a region flag) to `Part`, so the region rules apply only where asked.

#### 24. The HTML explorer embeds canonical JSON in an inline script, and canonical JSON does not escape `<`

- l.1588: "the graph as embedded JSON and inline script".
- l.703–704: "every other character is written as itself".

**Scenario:** A node label `</script><script>…` taken from a document ends the script block and runs code when the explorer is opened.

**Fix:** In the explorer only, escape `<`, `>` and `&` as `\u003c` and so on, or embed the JSON in a non-executed `<script type="application/json">` with `</` escaped.

#### 25. Signature and type mismatches

- `commit(repo, expected, message)` (l.1499) is not `Callable[[Pairs], T]` (l.1534), yet A.1 registers `binding.adapters.git.commit` "under `git.commit`" (l.2045–2046). It needs a closure, which should be stated.
- l.302–303 says "every one is hashable", but `Written[T].result: T` (l.1473) and `Field.default: object` (l.1698) may hold a list or dict.
- `SubsetError` has `source` (l.1701), but the table lists only `line, column, construct` (l.1767).
- The workflow `Missing` reuses `step`/`kind` with no stated values (l.1350).
- `GitSource` on an unborn `HEAD` (the first commit) is undefined (l.1495).

#### 26. A YAML example of the design is not valid YAML, yet every YAML example must be a corpus case

- l.155: "Every YAML example of this design is a corpus case".
- l.1734–1735 say the same.
- The include example has `- id: prepare` followed by `    …` (l.1132–1133), and later `    …` again. This is an implicit key with no `:`, which is invalid YAML and not a pipeline. Multi-line plain scalars are not addressed by the subset at all (l.1619).

**Fix:** Exempt elided examples explicitly, or complete them. State whether multi-line plain and quoted scalars are part of the subset.

#### 27. `issuers` and `repeats` give conflicting rules for earlier-run records

- D-ALATYR-OBSERVED-SCOPE, l.144: "A requirement may name `issuers`; then only records by them count, and an `INDEPENDENT` record of an earlier run counts at the same binding value."
- l.1094–1096: a `repeats` name "is closed only by a record of the **current run**".
- `Policy` (l.752–754) is per evidence kind, so it cannot express a per-name rule.

**Scenario:** A `repeats` requirement with `issuers: [ci]` and an earlier run's `INDEPENDENT` CI pass. One reading counts it and the other refuses it.

**Fix:** State that `repeats` takes precedence, and that the pipeline judges a `repeats` name with a per-requirement policy `(run[, stage])` for both kinds.

---

### What holds up

- **Single-pipeline step evaluator.** The four states and their precedence are consistent: `CLOSED` excludes reopened and exhausted spans, `EXHAUSTED` comes ahead of `BLOCKED`, and an action step is never `CLOSED`. An action step cannot sit in a loop span, because it cannot be a predecessor. `may_write` allowed exactly when the action step is `OPEN` gates every check before it. Stale evidence upstream blocks downstream through `CLOSED`-only predecessors.
- **Within one run, loop mechanics are sound.** That covers spent values (a retry at the same value spends no second round), reopening by value, exhaustion that holds at any value, and spans of parallel branches.
- **Write path.** One snapshot plus `may_write` plus `guarded` in a single `write_gate.write` call, operations keyed by write name, re-reading the whole snapshot, and git's `commit-tree` with `update-ref` compare-and-swap together give a real guarantee for the commit. `checkout_tree` correctly closes the gap between unstaged edits and the tests.
- **Evidence matching.** The reason precedence for `judge` is a deterministic sequential filter, the latest record by `seq` decides, and `EvidenceConflict` on a duplicate `seq` is well defined.
- **Views.** Filtering before traversal, with the gap-visibility order (the edge first, then the gap), prevents leaks for every listed query. Finding 16 is the exception.
- **Determinism.** BFS with neighbours expanded in `(relation, node)` order does yield the lexicographically smallest shortest path. Kahn's algorithm with the smallest ready id, the canonical-cycle definition and the support sort key are complete. The canonical JSON rules are precise, though `json.dumps` and `JSON.stringify` both need a custom string escaper to meet them.
- **The `d1` digest framing** (T/B tag, length-prefixed path and body, sorted paths) is unambiguous.
- **Stdlib-only implementability.** The import-isolation design (an allowlist plus a check for forbidden builtins via `ast`, and a fresh-interpreter import test for `yamlsub`) is implementable and catches the aliased I/O cases the plan lists. Nothing in the design needs a non-stdlib module.
- **Plan order.** Phases 1 to 4 reach the first host's commit gate without depending on later phases, apart from the digest clause in finding 21.

---

## 6. Codex review, round 4 (2026-12-25, as is)

Subject: commit `d26fadb`. Reviewer: codex-cli 0.179.0 on `gpt-6.2-sol`, `--sandbox read-only`, without the earlier findings.

I read all 2,092 lines of [docs/design/alatyr.md](../design/alatyr.md) and checked the manifest, source, and tests at that revision. I ran both scaffold tests directly on Python 3.11 and 3.14, and used Python, Node, PyYAML, and MarkdownIt for the probes below. The approval mechanism rejected the scratch Git command, so the Git findings cite behavior checked in the installed Git 2.53.0 manuals. The repository remained unchanged.

### Blocking

#### 1. **One downstream branch can open a sibling’s write at a snapshot that never passed their shared predecessor.**

Lines 1374–1376 say “an attestation is *handed on* when a downstream stage's attestation links to it” and make that sufficient for a linked stage to be `CLOSED`. Lines 1389–1390 say a write “refuses unless the stage is `OPEN`, then answers with the stage pipeline's `may_write`.”

**Failure.** `Build` attests commit `C1`. Its child `Publish` consumes `C1`, writes `C2`, and attests `C1 → C2`. A second child, `Deploy`, has yet to run. At `C2`, `Build` is `CLOSED` because `Publish` consumed its attestation. `Deploy` therefore opens and can write on `C2` if its local checks pass, even though its declared upstream handed it only `C1`. That same write cannot produce a linking `Deploy` attestation because its `before` is `C2`.

**Fix.** Check hand-off eligibility per incoming edge when opening a stage or allowing its write. An attestation used to close a completed branch must not authorize a sibling on a different binding.

#### 2. **The promised retry of a stale workflow tip cannot complete the hand-off.**

Lines 1371–1373 require that a stage’s “`before` value of the stage's `binds` equals the `after` value of that key in each upstream” attestation. Lines 1381–1382 say “A head moved outside the workflow makes the newest attestation stale, and only its stage runs again.” Phase 7 repeats that outcome at lines 1927–1929.

**Failure.** In the document’s example, `ci` attests `C1` and `release` writes `C2`. An external update moves the head to `C3`. The retained `release` attestation keeps `ci` handed on, so `release` can run again. A new `release` attestation starts at `C3`, however, and cannot link to `ci` at `C1`. Selecting the newest matching record now breaks the chain.

**Fix.** Define which upstream stages must re-attest after an external move and block the tip until that happens. If the intended behavior is to retry only the tip, specify an explicit reauthorization of the new starting binding and add it to the example and acceptance case.

#### 3. **A permitted read-only root stage can remain open after a valid attestation.**

Lines 1402–1404 require `binds` for “a stage with predecessors” and for “a root stage whose pipeline writes.” Lines 1375–1376 make closure depend on being “either handed on or, when the stage has `binds`, its `after` value of that key equals the context's current value.”

**Failure.** A one-stage workflow contains a read-only root with no `binds`. Its checks pass and `attest` succeeds, but the stage has neither a downstream consumer nor a binding to compare, so it remains `OPEN`. With a child, the root can remain open and block the child until a child attestation already exists.

**Fix.** Specify how an unbound root closes and what makes that closure stale. If every independently closable stage needs a freshness key, require `binds` at compile time. Also require a declared key to be present in both maps before comparing its values.

#### 4. **`attest` accepts a write receipt from a different stage or pipeline.**

Lines 1272–1274 say `attest` evaluates the stage on “the snapshot the stage's writes were decided on.” Lines 1279–1281 require “every step with `closes_by`” to be closed and accept a `Written` “of one of its writes whose `before` equals `context.bindings`.” The `Written` fields at lines 1469–1473 are `write`, `before`, `after`, and `result`.

**Failure.** Two stages both declare `publish` and start at binding `X`. The runner accidentally passes the first stage’s receipt into `attest` for the second. The second stage’s evidence now passes, and the name and `before` match. The second stage can close even though its gated write never ran. Re-evaluating the second pipeline does not establish which decision authorized the receipt.

**Fix.** Carry the gate’s pipeline digest, workflow and stage identity, and decision scope in the receipt. Require them to match in `attest`, and specify how evidence recorded after the write affects attestation.

#### 5. **The post-write source read can attest to a commit made by someone else.**

Lines 1479–1480 specify that `guarded` runs “`operation(expected)` and reads the sources again for `after`.” Lines 1283–1285 say the next stage binds to “what the write produced,” and line 1857 requires that “`Written.after` names it.”

**Failure.** The operation commits `C1` from `C0`. Another writer advances the head to `C2` before the post-write read. The receipt contains `result=C1` and `after.commit=C2`, and `attest` can hand off `C2` as the first operation’s result. I reproduced this interleaving with a Python fake source and operation. It occurs after a successful conditional write.

**Fix.** Have the operation return the authoritative values it produced for the bindings it changes. Keep later source observations separate, and define how the runner handles a successful write followed by a failed or conflicting read.

#### 6. **Resume records can bank rounds before the loop exhausts.**

Line 1062 defines exhaustion as attempts reaching “`rounds` × (1 + its resumes).” Lines 1069–1073 say “Only the `on_exhausted` party resumes an exhausted loop” and that “each such record grants another” allocation of rounds. Line 734 gives `seq` as the recording order “for this name.”

**Failure.** With `rounds=1`, an authorized party records `resume` before the first failure, or records two distinct resumes for the same exhaustion. The formula grants rounds for every record, so the required hand-off can be skipped. The failure and resume records have different names, so their sequence numbers cannot establish which exhaustion preceded which resume.

**Fix.** Give each exhaustion a stable identifier and accept at most one authorized resume for that exhaustion. Test early, duplicate, and late resumes against the same spent-value history.

#### 7. **The traceability gate hides the dangling prose citations it must report.**

Phase 8 requires “a dangling citation in its specifications” to be “a finding of its check command, named with its location” (lines 1939–1940). The appendix says “Citations in prose are `INFERRED`” and “every other finding reads at the default `SOURCE`” after making an exception for `orphans` (lines 2084–2086). The view serves an edge only when “its origin is at least `trust`” (line 605).

**Failure.** A specification cites a nonexistent decision in prose. The extractor emits an `INFERRED` `cites` edge and the build creates a gap. `dangling` at `SOURCE` filters out both. The command misses the exact citation Phase 8 asks it to report.

**Fix.** Give the host’s citation check an `INFERRED` view and keep the intended thresholds for unrelated findings. Make the acceptance fixture a prose citation so it exercises the origin filter.

#### 8. **A valid CommonMark fence can make the scanner miss a region later in the document.**

Lines 839–845 recognize fences “at column 1 only,” say the scanner “agrees with CommonMark on every line it recognises,” and identify the unsupported case of “a column-1 marker inside a top-level fence indented 1 to 3 spaces.” Lines 847–848 say an unclosed fence runs to the end and hides markers.

**Failure.** Open a fence with two spaces before three backticks, put `sample` inside, close it with three backticks at column 1, then place an allowed region at column 1. I parsed this with `MarkdownIt("commonmark")`, which reports one closed fence followed by the two marker comments. The specified scanner ignores the opening fence, reads the closer as a new opener, and reports the **later** required region missing. There is no marker inside the indented fence.

**Fix.** Recognize CommonMark’s permitted indentation for top-level fence delimiters while keeping markers at column 1, or explicitly detect and reject document structures that make the narrower scanner misread a later region. Add this closer case to Phase 3.

#### 9. **One mandatory YAML example cannot be parsed as YAML.**

Lines 1733–1736 say “Every YAML example in this design is one of its cases, read by both loaders.” The `steps` example at lines 1130–1147 contains standalone `…` lines at 1133 and 1146.

**Failure.** I extracted and ran `yaml.compose` on all the fenced YAML examples. The include example fails on the first `…`, where the parser expects a mapping key followed by `:`. A subset reader that accepts the snippet as written would violate the rule that “Every file in the subset is valid YAML” (line 1646).

**Fix.** Replace the placeholders with complete fields and make the example load successfully, or label it as pseudocode and give the corpus a complete YAML fixture.

### Major

#### 10. **Workflow stage identity is only local, but its evidence and attestations can be shared.**

Lines 1232–1233 define an attestation’s `stage` and scope as “run, session and stage.” Lines 1364–1367 match attestations by pipeline, digest, stage ID, and issuer. Lines 1397–1399 set the stage pipeline’s scope to the stage ID.

**Failure.** Two workflows invoke the same pipeline in a stage named `review`, with the same run, session, issuer, and binding. A shared store can return the first workflow’s attestation to the second, and every documented match field agrees. The same collision can let an observation from the first stage satisfy the second stage’s `OBSERVED` requirement. The stored attestation’s run is also unused by the matching rule.

**Fix.** Namespace stage identity by workflow in provider lookups, observation scopes, and attestation matching. Specify explicitly when attestations may be reused across runs within that namespace.

#### 11. **A loop can promise a ready restart while its entry step is blocked.**

Lines 1058–1061 say a spent value reopens the span and “`next_steps` offers `back_to` again.” Line 1018 assigns `BLOCKED` when “a predecessor is not `CLOSED`,” and line 1248 returns `Ready` only for `OPEN` steps.

**Failure.** `Setup → Prepare → Review` loops from `Review` to `Prepare`. Review fails, then `Setup` loses its binding evidence. `Prepare` is in the reopened span but its predecessor is now open. The loop prose offers `Prepare`, while the evaluator correctly offers `Setup`.

**Fix.** State that reopening invalidates closure and that `back_to` becomes ready once its external predecessors are closed. Add a loop fixture with a stale predecessor outside the span.

#### 12. **Distinct include remappings can still leave two instances sharing evidence.**

Lines 1156–1160 say that “one instance's record never closes the other” and also that “The same check of the same value is legitimately shared.” Lines 1161–1163 reject instances only when they have “the same remapping.”

**Failure.** A fragment checks `lint` on `content` and `config-ok` on `config`. The front and back instances remap `content` to different keys and both leave `config` unchanged. The declarations compile, and one `config-ok` record closes both corresponding requirements. Comparing raw maps has a second ambiguity when an omitted mapping and an explicit identity mapping produce the same effective bindings.

**Fix.** Define duplicate detection over effective mappings and specify whether partial overlap is intentional sharing or an error. Test partial overlap and explicit identity maps.

#### 13. **The write adapters accept one-shot iterables but require repeated reads from them.**

Lines 1533–1538 accept `sources: Iterable[Source]`, take a snapshot, then pass `sources` to `binding.guarded`. Lines 1477–1480 require guarded reads before and after the operation. The workflow adapter takes the same input at lines 1569–1573.

**Failure.** Supply `iter([source])`. `context` consumes it, and an implementation following the written call sequence passes an exhausted iterator to `guarded`. A valid write is refused for a missing owner. A direct `guarded` call can similarly lose its post-write sources. I checked the exhaustion behavior with Python’s list iterator.

**Fix.** Materialize sources once at each public boundary that needs multiple passes, or require a reusable collection in the signatures. Include a one-shot iterator in the fake-source cases if `Iterable` stays public.

#### 14. **The Git compare-and-swap checks the commit ID but can update a different branch.**

Lines 1494–1496 derive bindings from `git rev-parse HEAD` and `git write-tree`. Lines 1500–1501 prescribe `git update-ref HEAD <new> <expected commit>`, “which fails if HEAD moved.” Phase 2 repeats that claim at line 1856.

**Failure.** Branches `main` and `other` both point at `C0`. The runner verifies a write on `main`, and the repository switches to `other` at the same commit before the update. The commit and tree bindings can all remain equal. The installed `git-update-ref(1)` documents that this form dereferences the symbolic ref and compares its object ID. The update can therefore advance `other`.

**Fix.** If the write targets the branch selected when the gate ran, capture that identity and include it in the conditional ref update. If the guarantee is only about the parent and tree, narrow the “HEAD moved” claim and test same-commit branch switches explicitly.

#### 15. **A temporary index does not establish that the Git test checkout represents only the staged tree.**

Lines 1503–1505 prescribe an empty destination, a temporary index, `git read-tree`, and `git checkout-index --prefix`. Lines 1512–1515 say a passing check describes the staged tree, and lines 1876–1877 require refusal when the staged file is broken but the working copy holds a fix.

**Failure.** Git checkout can run a configured smudge filter that transforms the staged blob before the test reads it. A filter may consult the working copy or external files, so broken staged bytes can test green after transformation. I checked the installed `gitattributes(5)` documentation for checkout filters and `git-check-attr(1)` for the distinction between index-only and working-tree attribute lookup.

**Fix.** Define whether the checked object is raw tree content or a specified checkout of it. For checkout semantics, define which attributes, configuration, and filters may affect materialization, and test that unstaged inputs cannot supply the fix.

#### 16. **Graph view defaults and coverage differ across the decision, signatures, and Plan.**

Line 150 says “The default `View()` serves public scopes at `SOURCE`.” The query table has `order(graph, relation, *, view)` (line 622), and the versioning signatures at lines 1432–1436 omit `view`. Phase 5 requires that “a call without a view serves only the public scope at `SOURCE`” (lines 1893–1895).

**Failure.** `order(graph, "requires")` is required to produce a public answer by Phase 5, but raises a missing-argument error under the displayed signature. With a public old edition and a private new edition, a caller following the displayed `history` signature has no way to request a public-only history.

**Fix.** Put the intended defaults in the signatures and define how versioning and `node_state` handle a subject hidden by the view. Include direct calls for omitted views and hidden subjects.

#### 17. **An over-budget conditional component has no agreed `order` result or typed error.**

Lines 674–677 make a component with more than 256 branches “unproven” and say “`order` over that relation refuses with it.” Line 681 says a cycle that exists only in another branch “blocks nothing.” The query table and typed-error table specify `CycleError` with a canonical `cycle` (lines 622 and 1770).

**Failure.** Two nodes form a cycle in the union of branches, but the two opposite edges require contradictory values of one key. Add enough other conditions for the component to exceed 256 branches. At a concrete `when`, Kahn’s algorithm can return an order, while the global branch rule says to refuse. An implementation following the refusal rule has no actual cycle to put in `CycleError.cycle`.

**Fix.** Specify whether concrete-view `order` requires a global acyclicity proof. Give any unproven-component refusal a typed representation separate from a real cycle, and test both cases.

#### 18. **The date grammar disagrees on offsets and leaves calendar and range errors open.**

Lines 381–383 specify `YYYY-MM-DD` or `YYYY-MM-DDThh:mm:ssZ` and comparison after normalization. Lines 707–710 also allow an offset “`±HH:MM`” and require UTC conversion before comparison.

**Failure.** The first grammar rejects `2026-01-01T00:00:00+05:30`, while the second yields `2025-12-31T18:30:00Z`. I checked `datetime.fromisoformat` and Node’s `Date`: Python refused `2026-02-29` and `24:00:00`, while Node normalized them into the next month or day. Python’s UTC conversion overflowed for `0001-01-01T00:00:00+01:00`, while Node produced a year-zero timestamp.

**Fix.** Give one lexical grammar and explicit Gregorian, clock, offset, and normalized year limits. Define refusal behavior for declarations and `View.at`, and add positive offset and boundary cases.

#### 19. **The YAML block-scalar emitter rule cannot preserve some ordinary strings.**

Line 1627 refuses “explicit indentation indicators.” Lines 1717–1721 prescribe two-space indentation and “`|-` for one that ends with none.” Line 1723 requires round-tripping corpus values.

**Failure.** Emit the value `"  a\n  b"` as `|-` under a mapping key. With no explicit indentation indicator, YAML infers the indentation from the first content line and strips the two spaces that belong to both lines. I checked that `yaml.BaseLoader` reads `x: |-\n    a\n    b\n` as `{"x": "a\nb"}`. With `"  a\nb"`, straightforward emission instead makes the second content line insufficiently indented, and the parser rejects it.

**Fix.** Use a double-quoted fallback whenever the selected block form cannot round-trip, and define precisely when that fallback applies. Add cases with leading spaces, whitespace-only lines, and trailing newlines.

#### 20. **The YAML comment rule can strip text from pipeline instructions.**

Line 1632 says “`#` starts a comment at the start of a line or after whitespace, outside quotes.” Line 1618 includes `|`, `|-`, `>` and `>-`, and line 1583 says the renderer includes instructions “verbatim.”

**Failure.** For `instructions: |\n  # Review\n  Use the label #check.\n`, a scanner applying the comment rule outside single and double quotes can erase the heading and part of the second line. In YAML block scalar content, both hashes are literal.

**Fix.** Define comment recognition in terms of parser context and explicitly exclude block scalar content. Add a corpus example with a Markdown heading and an inline hash.

#### 21. **The corpus defines canonical JSON spelling but leaves shared result and fixture shapes undecided.**

Lines 1752–1760 give `{call, args, context: {bindings, scope}, expect}`, sequences of fake provider and source results, and `{"value": …}` in canonical JSON. Lines 374–377 put `condition` inside an edge-key array, and line 1239 hashes the pipeline’s “compiled form in canonical JSON.”

**Failure.** One twin encodes a clause as `{"key":"goal","op":"in","values":["exam"]}`, the other as `["goal","in",["exam"]]`. Both serialize canonically, but they produce different edge keys and can produce different compiled digests for the same pipeline. The envelope also gives no wire representation for `bytes` from `report.dump`, or a reference syntax for using a parsed or compiled value from an earlier step.

**Fix.** Publish a small set of canonical wire schemas for keys, compiled forms, results, errors, byte values, and ordered maps. Define input and step references and fake read consumption, then include a complete multi-step example with exact expected bytes.

#### 22. **The typed-error table cannot encode all the conflicts required by the body.**

Line 147 makes `seq` unique “per evidence name (per node for stamps)” and says different records with one sequence raise `EvidenceConflict`. Line 1773 defines that error with `name` and `seq`, raised by “reading evidence.” Lines 1700–1704 give `SubsetError` a `source` field, while line 1767 lists only `line`, `column`, and `construct`.

**Failure.** `node_state` reads two stamps for node `spec` with the same `seq` and different digests. The decision requires a conflict, but the table gives no stamp subject field or raising call. For a YAML error, two implementations can also disagree on whether `source` participates in conformance.

**Fix.** Add a stamp conflict row or explicitly define the stamp mapping onto `EvidenceConflict`, including raising calls. Align the `SubsetError` row with its class and distinguish public fields from any fields intentionally ignored by the harness.

#### 23. **Pinning the corpus Unicode version does not make the supported runtimes use it.**

Lines 565–572 use Unicode categories for word boundaries and require Python and JS to “normalise and classify by the same version.” Lines 1743–1751 set the Python floor and require an ES-module twin with byte-identical answers.

**Failure.** I checked U+16EA0 with Python’s `unicodedata.category` and Node’s `\p{L}`. Python 3.11 uses Unicode 14.0 and Python 3.14 uses 16.0, both treating that character as unassigned. Node 24 uses Unicode 17.0 and treats it as a letter. For alias `cat` in `U+16EA0` immediately followed by `cat`, the Python boundary rule permits a mention and the JS rule rejects it.

**Fix.** Define how the implementations obtain the same normalization and category data, such as shipping tables for the pinned version. Include a boundary case involving a character whose category differs between supported runtimes.

#### 24. **Phases 1 and 3 require behavior that the Plan assigns to later phases.**

Phase 1 requires `yamlsub` to handle “its own corpus” (line 1841). Lines 1733–1736 put every YAML example in that corpus, including the later composition and workflow examples. More directly, Phase 3 requires that an indented marker “stays in the digest” (lines 1869–1870), while Phase 6 first lists `digest` as a deliverable (line 1902).

**Failure.** A Phase 3 implementation can ship `regions` and `replace` exactly as scoped, yet cannot satisfy the digest assertion through a public call. Phase 1 can parse later YAML examples as untyped values, but the wording also allows the harness to require typing fixtures against schemas whose domains are scheduled for Phase 7.

**Fix.** Move the digest assertion to Phase 6 or schedule `digest` with regions. Say which YAML cases are parser-only in Phase 1 and when their domain-schema expectations become active.

#### 25. **The package metadata excludes the stated Python floor.**

The design says “The Python floor is **3.11**” (line 107) and repeats the syntax and API floor at lines 1743–1744. [pyproject.toml](../../pyproject.toml) documents the dev-tool reason and declares `requires-python = ">=3.12"` at line 11.

**Failure.** Both scaffold tests pass when directly loaded on Python 3.11.16. Reading the manifest with `tomllib` and checking the specifier with `packaging` confirms that a Python 3.11 consumer is outside the package’s declared install range. The dev-tool explanation accounts for the mismatch, but does not change consumer metadata.

**Fix.** Distinguish the language/API baseline from the supported installation baseline in the design. If 3.11 is the consumer floor, resolve the dev-tool pin independently of the distribution metadata.

### Minor

#### 26. **The post-write acceptance line treats `OPEN` as persistent state.**

Lines 1827–1828 say an action step whose predecessors are `CLOSED` “stays `OPEN` after its write.” Lines 1021–1024 derive state anew when bindings move. In the actual pre-commit example, review binds to `change` (lines 2023–2026), which includes the head commit (lines 2039–2043).

**Failure.** The reviewed commit succeeds. On the next call the new head changes `change`, invalidates the review pass, and makes the action `BLOCKED`. An unconditional Phase 1 assertion would reject the intended evaluator.

**Fix.** Qualify the acceptance with “when its predecessors remain closed.” Pair it with a write that moves a gating binding and blocks the next call.

#### 27. **The isolation test needs an explicit exception for the parent package.**

Lines 283–285 say importing `alatyr.yamlsub` fails the test “if any other `alatyr` module is then loaded.” Lines 1835–1836 repeat that acceptance.

**Failure.** Importing a Python subpackage automatically loads its parent. I checked with `import email.mime` in a fresh interpreter and observed both `email` and `email.mime` in `sys.modules`. A literal check would reject even an empty `alatyr/__init__.py`.

**Fix.** Allow the root package and the `alatyr.yamlsub` subtree. Fail when the import loads another alatyr module.

### What holds up

- The pipeline’s core closure rule works for a linear chain. Stale evidence on `A` blocks `B` and `C` even with fresh downstream records. Keeping outward writes on action steps also makes it possible to run a check before it produces its own evidence while still requiring that check to close before a write.
- Per-support origin, checking declarations before merging, and excluding unresolved edges from coverage work together. An accepted support cannot legitimize a separate invalid declaration, and a citation typo stays reportable without supplying coverage.
- The branch-equivalence rule for unset and unlisted values is sound for the specified `in` and `not` clauses. I checked the six-key example with `itertools.product`, which produces 64 branches. The branch cap bounds work inside a candidate component without requiring enumeration of elementary cycles.
- The canonical JSON spelling rules are precise at the token level. Python and Node both emit short control escapes by default, so both need the specified custom escaping to produce `\u00xx`. The lexical integer rule addresses a real runtime difference I reproduced with Node parsing `1.0000000000000001` as `1`.
- The `d1` text/binary discriminator and byte-length frames give an unambiguous digest input. I checked a text/binary pair by constructing the frame bytes and hashing them with `hashlib.sha256`. The basis map also correctly detects replacement of one reviewed neighbor by a different ID with identical content.
- The Git design makes the right distinction between reviewing a staged diff at a `(parent, tree)` pair and testing a tree alone. The installed `git-commit-tree(1)` and `git-update-ref(1)` support constructing the commit on the selected tree and parent and conditionally publishing it by object ID. The document correctly limits what a preliminary index check in a hook can guarantee.
- The current `src/` and `tests/` match a package scaffold. The root has no domain re-exports, the manifest has no runtime dependencies, and both existing tests passed on Python 3.11 and 3.14. There is no engine implementation at this revision against which to run the proposed graph, workflow, region, or corpus cases.

---

## 7. Opus 5.6 review (2026-12-25, as is)

Subject: commit `d26fadb`. Reviewer: a separate Claude session on `claude-opus-5-6`, without the earlier findings.

Model: claude-opus-5-6 (Opus 5.6), per my system prompt.

I read all 2092 lines, plus `pyproject.toml`, `src/` and `tests/`. No repository file was changed, and `docs/reviews/` and the backlog were not read.

**What I ran**
- A small model of the hand-off chain rule (L1371-1376), in Python.
- PyYAML with `BaseLoader`, for the emit rules and the YAML examples.
- markdown-it-py in CommonMark mode, for the fence rules.
- git 2.53 in temporary repositories, for `commit` and `checkout_tree`.
- Python 3.14 `unicodedata`, `datetime` and `int`, and Node number handling.

Findings marked *(run)* rest on one of these. The others come from reading the text. A script checked the quotes against the file; line numbers give the line where the quote starts.

### Blocking

**1. A stale downstream attestation keeps its upstream stages `CLOSED`, so the second release goes out on a commit CI never saw.** *(run)*
- L1374: "an attestation is *handed on* when a downstream stage's attestation links to it;"
- L1381: "A head moved outside the workflow makes the newest attestation stale, and only its stage runs again."
- L1928: "a head moved outside the workflow then makes only `release` stale;"
- L140: "the stage must be `OPEN` (every upstream stage `CLOSED` at the current snapshot)"
- Scenario: `develop` C0→C1, `ci` attests C1, `release` C1→C2. Someone then commits C3 outside the workflow.
  - The old `release` attestation (before = C1) still links to `ci`, so `ci` is still handed on and `CLOSED`.
  - `release` is therefore `OPEN`, and `workflow.may_write` lets it write on C3, provided its own pipeline's checks pass there. CI attested only C1.
  - The model gives `develop CLOSED, ci CLOSED, release OPEN`. The same C3 arriving before the first release correctly gives `ci OPEN, release BLOCKED`.
  - Once the second release is attested, `ci` turns `OPEN`, so the violation shows only after the write.
- Fix: a stage may open for a write only if its upstream's `after` value equals the current value of its `binds`. A "handed on" link should count only while the consuming attestation is itself current or handed on. The acceptance line at L1928 then has to change, because it currently asserts the hole.

**2. A workflow runs once: a closed stage cannot be reopened, neither to fix a red CI nor to start a second delivery.** *(run)*
- L1389: "It refuses unless the stage is `OPEN`,"
- L1364: "**An attestation matches** a stage (D-ALATYR-ATTEST) when its `pipeline` and `digest` are those of"
- L1233: "scope: Pairs                     # the context's scope: run, session and stage"
- Scenario A: `develop` commits C1 and CI fails on it. The developer stages a fix. The head is still C1, so `develop` is `CLOSED` and `workflow.may_write("develop", "git.commit")` refuses the fix. `ci` cannot pass, and the workflow is stuck.
- Scenario B: the delivery finishes at C2 and a new run starts. An attestation's `scope` is recorded but takes no part in matching, so the old run's attestations close every stage. The first commit of the new run is refused.
- The only way out is to commit outside the gate that L1390-1392 tells the host to use.
- Fix: decide how a stage reopens. Options are to match attestations on `run`, so a new run starts clean, and to add a declared back edge or an explicit reopen record for "CI failed, develop again". Matching on `run` alone solves B but not A. Add acceptance lines for both.

**3. `repeats` says a record "of either kind" closes the name, while the requirement it names has a kind that must hold.**
- L1094: "Such a name is closed only by a record of the **current run**, and inside a workflow of the current stage, of either kind,"
- L116: "Every `closes_by` requirement must hold, binding kind included"
- L1808: "observed evidence does not satisfy an independent requirement;"
- Scenario: a step declares `closes_by: {name: tests, kind: independent, …}` and `repeats: [tests]`. The agent records an `OBSERVED` pass in this run. By L1094 the step closes and can open a write; by L1808 it must not.
- L1077-1080 leaves a second question open: whether an `OBSERVED` record from another session of the same run closes a repeated name.
- Fix: say that `repeats` only adds `run` (and `stage`) to the scope keys for that name, and that the requirement's own `kind` and the policy's `session` key still apply. Alternatively, drop `kind` from a repeated requirement explicitly.

**4. The `emit` rules break the round trip that Phase 1 requires.** *(run)*
- L1719: "`|` for a multi-line string that ends with one line break, `|-` for one that ends with none, and a double-quoted scalar otherwise;"
- L1723: "`parse(emit(v)).value == v` holds for every value in the corpus."
- L1627: "the chomping indicator `+` and explicit indentation indicators."
- Following the first rule literally and reading back with PyYAML:
  - `"  a\nb\n"` is a parse error. Its first line is indented, which needs the refused indentation indicator.
  - `"\n"` reads back as `""`.
  - `"a\r\nb\n"` reads back as `"a\nb\n"`.
  - `"a\x01\nb\n"` is not valid YAML.
- Fix: use a block scalar only when the first non-empty line does not start with a space, some line is non-empty, and the text has no `\r` or other control character except `\n`. Use a double-quoted scalar otherwise. Put these four values in the corpus.

### Major

**5. A new run lifts loop exhaustion without a `resume`, and can close a value the earlier run had spent.**
- L167: "Only a `resume` lifts it."
- L1820: "failing attempts are counted per run, so failures in an earlier run spend nothing;"
- L1084: "`INDEPENDENT` evidence counts across runs at the same binding value."
- Scenario (A.1, `rounds: 2`): in run r1 the review fails at v1 and v2, the loop is exhausted, and a later `pass` is recorded at v2. The write is refused in r1.
  - The host starts run r2 at v2 and re-runs `tests` and `checks`. The loop now has 0 attempts, and r1's `INDEPENDENT` pass is the latest record.
  - `review` is `CLOSED` and the commit is allowed. The `on_exhausted` owner was never asked.
- Fix: either count a loop's attempts at the scope its evidence crosses (across runs for an `INDEPENDENT` `on`), or state that starting a run is itself an owner act and must be controlled by the host.

**6. `Written.after` credits the stage with changes made by others.**
- L1472: "after: Pairs                            # the same sources, read again after the write"
- L1283: "`after` is `context.bindings` updated by `written.after`, so the next stage binds to what the write produced,"
- Scenario: `release` makes C2, and a colleague commits C3 before the sources are re-read. `after.commit` is then C3, the attestation says the stage produced C3, and as the newest attestation it equals the head. `release` is `CLOSED` on a commit it never checked.
- If the re-read raises instead, the write has happened but no `Written` exists, so the stage can never be attested.
- Fix: let the operation report the bindings it produced (git's `commit` already returns the new commit). Build `after` from that, and report any other movement separately.

**7. A stage can write past one of its own checks, and `attest` then refuses it.**
- L165: "Every write a stage makes is thus gated by the checks of the snapshot it was decided on"
- L1244: "allowed when that step is `OPEN`, so every check before it is `CLOSED`"
- L1279: "every step with `closes_by` is `CLOSED` at `context`;"
- Scenario: a stage has `tests → commit` plus a `lint` step with no successor. `may_write` ignores `lint`, so the commit lands with lint failing or missing. `attest` then refuses with `stage-open`. No rule requires `lint` to precede the action step.
- Fix: in a stage with an action step, make it a compile error for a `closes_by` step not to be an ancestor of that action step. Add an acceptance line.

**8. Some legal workflow shapes can never complete.** *(run)*
- L1371: "a stage's attestation *links* when it matches, every upstream stage's attestation links, and its `before` value of the stage's `binds` equals the `after` value of that key in each upstream stage's attestation;"
- Join: `j` comes after `a` and `b`, and both write `commit`. Their `after` values are C1 and C2, so no single `before` equals both. Re-running `a` gives C3 and makes `b` stale, and so on; `j` stays `BLOCKED`.
- Fork: `ci` and `lint` both follow `develop`. If `release` moves the head to C2 before `lint` runs, `lint` is `OPEN`, but its attestation at C2 can never link to `develop`'s C1.
- Fix: refuse at compile time a join of branches that write the same `binds` kind, and a writing stage that is parallel to another consumer of the same upstream value. Otherwise, define how such stages link.

**9. A root stage without `binds` is either never closed or closed forever, depending on how the rule is read.**
- L1375: "a stage is `CLOSED` when its attestation links and is either handed on or, when the stage has `binds`, its `after` value of that key equals the context's current value."
- L1402 (compile errors): only roots that write must declare `binds`, so a read-only root without it is legal.
- Scenario: root `audit` has no `binds`, and `deploy` follows it. In one reading `audit` closes only once `deploy` has attested, and `deploy` cannot open until `audit` closes, which is a deadlock. In the other, one matching attestation closes `audit` permanently, whatever changes.
- Fix: require `binds` on every stage. This is the simplest rule and removes the special case.

**10. An unattended runner that follows `next_steps` is told to repeat the outward write.**
- L1251: "An unattended runner picks the next step itself from `next_steps`,"
- L1827: "an action step whose predecessors are `CLOSED` is `OPEN` to `check`, `next_steps` and `may_write` alike, and stays `OPEN` after its write;"
- Scenario: in `publish-flow` (L943-975), publishing need not change `content`. After such a publish, `next_steps` returns `Ready(publish)` again and `may_write` allows it, so the runner publishes until stopped. Git escapes only because a commit moves `change`.
- `OPEN` after the write is an owner decision and can stand. What is missing is a completion signal for the runner.
- Fix: state that a runner stops after a successful `Written` for the action step, or let `next_steps` take the run's `Written` records and leave that step out.

**11. `commit` drops merge parents and can commit to the wrong branch, and neither is visible in the snapshot.** *(run)*
- L1500: "commits exactly the expected tree on the expected parent with `git commit-tree`,"
- L1494: "kinds: ("commit", "tree", "change")"
- Merge: with `git merge --no-commit` in progress, the described sequence succeeded (exit 0). It produced a commit with one parent, left `MERGE_HEAD` in place, and `git branch --no-merged` still listed the merged branch. The merged content is committed but the merge is not recorded.
- Branch: after switching to another branch at the same commit with the same index, `commit`, `tree` and `change` are all unchanged. The compare-and-swap succeeded and the commit went to the other branch.
- Fix: refuse while `MERGE_HEAD` (or a cherry-pick or rebase in progress) exists. Add the symbolic ref of `HEAD` to the snapshot, and update that ref by name.

**12. `checkout_tree` lets an unstaged `.gitattributes` change the files the tests run on.** *(run)*
- L1504: "writes the files of `tree` into the empty directory `dest`, apart from the working copy and the index,"
- Scenario: `t.txt` is staged with LF, and the working copy has an unstaged `.gitattributes` with `*.txt text eol=crlf`. Run from the repository with the commands the design names, `git read-tree` plus `git checkout-index --prefix` wrote `t.txt` with CRLF into `dest`. The blob in the tree has LF, so a `pass` describes bytes that are not the staged tree's, which is what D-ALATYR-INDEX-RUN is meant to prevent.
- Fix: run `checkout-index` with a work tree that is not the user's (for example `GIT_WORK_TREE=dest`; I did not test this), or otherwise take attributes from the tree. Add this case to Phase 2's acceptance.

**13. The unmet-requirement reasons do not cover mixed records.**
- L800: "`stale-binding` — no record at the current binding value;"
- L801: "`wrong-issuer` — records at that value, none by a listed issuer;"
- L802: "`wrong-scope` — records at that value, none sharing the policy's scope keys with the context;"
- Scenario: at the current value, record A is by a listed issuer but from another run, and record B is from this run but by an unlisted issuer. Neither `wrong-issuer` nor `wrong-scope` is literally true, and `outcome` has no matching record. No reason applies.
- The same gap appears when a record of the wrong kind is at the current value and one of the right kind is at an old value.
- Two more cases have no answer: the context has no value for the requirement's binding kind, and where `exhausted` (L1193) falls in the order.
- Fix: define the reasons as successive filters (name, kind, binding, issuer, scope, outcome), naming the first filter that leaves nothing. Place `reopened` and `exhausted` explicitly, and make a missing binding kind a typed error.

**14. An indented closing fence, valid in CommonMark, makes the scanner misread the rest of the document.** *(run)*
- L841: "It closes on a line that starts with the same character, at least as long, with nothing after but spaces or tabs."
- L844: "so the scanner agrees with CommonMark on every line it recognises."
- Scenario: a fence opens at column 1 and closes with two spaces of indent, followed by a real region and later a fenced example containing a marker. CommonMark closes the first fence and treats the region's markers as live.
  - The scanner stays inside the fence, so the real region counts as text and the host sees `region-missing`.
  - The next column-1 fence then closes the first one, so the example's marker counts as real.
- A column-1 fence line inside a multi-line HTML comment opens a fence for the scanner but not for CommonMark. The "Not supported" list (L845) covers neither case.
- Fix: for a fence opened at column 1, accept a closing line with up to 3 spaces of indent, as CommonMark does. Add the HTML-block fence to the unsupported list.

**15. `digest` normalises line endings before looking for markers, but `regions` and `replace` do not say they do.**
- L828: "normalised to NFC, and has CRLF and CR turned into LF."
- L849: "A marker counts only outside a fence, as a whole line starting at column 1, no tab and nothing else:"
- Scenario: a document has CRLF endings. `digest` finds and strips its regions. `regions(text)` sees a marker line ending in `\r`, which is not an exact match, so a required region is reported as `region-missing`. If an implementer accepts the `\r`, `replace` still inserts an LF body into a CRLF file.
- Fix: define a line terminator (`\n` or `\r\n`, nothing else) for all three calls, and say which line endings `replace` writes.

**16. The `versioning` calls read a graph without a view, so they can expose hidden editions.**
- L583: "Every call that reads a graph — each query, `proposals` and `diff` included, the reports and `node_state` — reads it through a view"
- L1432: "def history(graph: Graph, node: str, scheme: Scheme) -> History: ..."
- Scenario: a draft edition has `scope: internal`. `history` on the public edition returns the hidden id, and `current` may return it as the answer.
- It is also unstated whether a `PROPOSED` `supersedes` edge counts. If it does, a model's proposal can create a `version-fork` and make `current` raise, although L403-404 says such an edge "joins no query answer".
- Fix: add `view: View = View()` to `history`, `current` and `as_of`, with an acceptance line. The alternative is to require the caller to pass `served(graph, view)`.

**17. Canonical JSON fixes the bytes, but nothing defines the objects being written.**
- L1239: "SHA-256 over its compiled form in canonical JSON"
- L701: "**Canonical JSON**, for the dump, `report.json` and the corpus:"
- L582: "Every query takes the graph first and returns typed results."
- The compiled form's fields are not listed. Two honest implementers can differ on whether `title` is included, whether a defaulted `on` is filled in, whether an empty `issuers` appears, how steps are ordered, and whether the digest has a prefix. Their pipeline digests then differ, and an attestation written by one twin is `wrong-pipeline` to the other.
- The same gap covers the dump's node and edge records and their order, whether `Origin` is a name or a number, how a `Clause` is encoded inside an edge key, and the result types of `cycles`, `reach`, `path`, `neighbourhood`, `Diff`, `Judgement` and `Region`. None of these has a declaration.
- Fix: add one table that gives the JSON form of every type that is stored, digested or compared, and dataclasses for the missing result types. The compiled pipeline form is needed first.

**18. The corpus format cannot be implemented as written, and it contradicts the plan about adapters.**
- L1753: "`steps` lists `{call, args, context: {bindings, scope}, expect}`."
- L1758: "so a case can move a binding between a verdict and a write."
- L1941: "Adapters are per language and are not part of the corpus."
- Undefined: how `args` refers to an input file or to an earlier step's result (a graph from `build` passed to `order`), where fake providers and sources are declared, and the YAML form of a node or edge declaration, which L1754 assumes exists.
- The two cases that justify the fake sequences, a `fail` or a move between a preview and a write, exercise `write_gate`, which is an adapter. `WriteRefused` and the adapter uses of `Moved` are in the typed-error table for the same corpus.
- Fix: write out one complete `case.json` covering build, query and a write, and define its reference syntax. State that usage adapters are in the corpus and only tool adapters are out.

**19. The YAML subset is listed but not specified, and one of the document's own examples is not valid YAML.** *(run)*
- L1632: "`#` starts a comment at the start of a line or after whitespace, outside quotes."
- L1734: "Every YAML example in this design is one of its cases, read by both loaders."
- The comment rule makes no exception for block scalars. Taken literally, it removes `# Heading` from an `instructions: |` block; YAML keeps it.
- Not stated either way:
  - plain scalars that continue on the next line;
  - flow collections across lines, and trailing commas;
  - a single leading `---`;
  - sequences at the same indent as their key;
  - `[a: b]`, which full YAML reads as a mapping inside a sequence.

  PyYAML accepts all of them, so one twin may accept what the other refuses.
- The include example (L1130-1147) contains bare `…` lines. A cut-down copy with the same `…` line fails in PyYAML with a scanner error, so the example cannot serve as a corpus case.
- The full-parser comparison (L1647) also needs an exception. PyYAML reads the escaped pair `\ud83d\ude00` as two surrogates, not one code point.
- Fix: give a short grammar with an accept or refuse decision for each item above, exempt block scalars from the comment rule, and complete the include example.

**20. The same bad input is assigned to two error types.**
- L1711: "a `record` types each declared field, gives an absent optional field its `default`, and refuses an unknown key."
- L1714: "Otherwise it raises `SubsetError`,"
- L1254: "A pipeline that fails to compile is rejected with the reason. The cases are:" and that list ends with "an unknown field" (L1271)
- L1766: "| `CompileError` | `findings` | `pipeline.load`"
- Scenario: a pipeline file contains `rolle: author`. An implementer using `typed` with a record raises `SubsetError{line, column}`; one following the compile list raises `CompileError{findings}`. The corpus compares errors by type, so the twins disagree. `rounds: two` has the same problem, while `rounds: 101` is clearly a compile error.
- Fix: say whether `load` wraps `SubsetError` into `CompileError`, and which findings result.

**21. The typed-error table is called the single owner, but many refusals in the text have no type.**
- L170: "One table of typed errors is the single owner of their types, fields and raising calls"
- Missing or incomplete:
  - `digest` raises `ValueError` (L827), and invalid UTF-8 has no type;
  - a binding kind owned by two sources (L1476), and an expected kind no source owns (L1484);
  - a revision not in the scheme's tuple (L1441);
  - `trust` below `COMPUTED` (L592), and `when=ALL` refused (L660);
  - `order` refusing on `too-many-branches` (L676), where `CycleError` has only `cycle`;
  - a `seq` or integer refused when read (L789-793), and a bad date (L709);
  - an unknown step, stage or node id passed to a call;
  - `attest` given an action step without `writes`, or a `written` when the stage has no action step;
  - `SubsetError.source`, which the class declares and the table omits.
- Fix: complete the table, and check it against the text whenever a rule says "refuses" or "is an error".

**22. An alias of a registry entity that has no declared node has no defined result.**
- L503: "a node id stays as it is, and any other end is looked up by exact alias in the registry, if one is given"
- L504: "An end that resolves to nothing stays unknown."
- Scenario: the registry has entity `concept/x` with alias `X`, but no extractor emitted a node `concept/x`. An edge targets `X`. The end did resolve to something, yet no such node exists.
- Possible results are a gap `gap/X`, a gap `gap/concept/x`, a node created from the entity's `kind`, or an edge with a missing end. The first two give different edge keys and therefore different dumps.
- Fix: say that an alias resolving to an undeclared id is unknown, and fix the gap id as the resolved entity id or as the written reference.

**23. Most rules that keep bad data out of a graph have no acceptance line.**
- L1791: "`model`, `ontology`, `build`, `graph`, `order` and `cycles`,"
- Phase 1 delivers the ontology loader and `build`, but its acceptance lines cover the pipeline, evidence, YAML, isolation and, for `build`, only the surrogate check. Phase 5 adds alias resolution. No phase tests:
  - the ontology load failures (L474-478);
  - `node-conflict` and `edge-conflict`;
  - an `INFERRED` support without a quote;
  - `proposed-unknown-node` and `no-known-end`;
  - `valid_from` not before `valid_to`;
  - the effect of `change` and `gates`.
- Scenario: a build that turns a `PROPOSED` edge's unknown end into a gap, which D-ALATYR-GAP forbids, passes every phase.
- Fix: add one line to Phase 1 requiring a case for each rejection in § Building a graph and each ontology load failure, and one to Phase 5 for `change` and `gates`.

### Minor

**24. Loop `resume` records have two undefined edges.**
- L1062: "The loop is exhausted when its attempts reach `rounds` × (1 + its resumes)."
- L771: "If a requirement names evidence with no provider, the call raises `ProviderMissing`."
- `loop:<step id>` is not a requirement, so a host that registers no provider for it gets either `ProviderMissing` or zero resumes, depending on the implementer. A `resume` recorded before exhaustion also counts by the formula, although L1069 speaks only of resuming "an exhausted loop".
- Fix: state that a missing loop provider means no resumes (or is an error), and whether an early `resume` counts.

**25. Two definitions of a segment disagree for marks with combining class 0.** *(run)*
- L556: "each a base character with the combining marks after it,"
- L557: "A boundary is a position before a character of combining class 0 where NFC of the segment before it, followed by that character, equals that segment's NFC followed by it"
- Scenario: in `कि`, the vowel sign U+093F has category `Mc` and combining class 0, and NFC leaves the pair unchanged. By the second definition there is a boundary before it, so alias `क` matches inside the syllable. By the first, and by L565's rule for marks, it must not.
- Fix: add "and is not of category `M*`" to the boundary rule, with a corpus case.

**26. Several outputs the corpus compares have no defined order or precedence.**
- L698: "Findings sort by severity, code, subject, location and message;"
- `severity` can sort by rank (error, warning, info) or by value (error, info, warning).
- Also undefined:
  - the order of `Verdict.missing`, and of `NodeState.reasons` with its exact strings;
  - which kind `Moved` names when several moved, which is always the case with `GitSource` because `change` moves with `commit` or `tree`;
  - which `RegionError` wins for a line that is both nested and not allowed, and whether an unmatched `begin a … end b` reports `a` or `b`;
  - whether `order` lists nodes that have no edge of the relation;
  - whether `Verdict.round` is set for every span step or only the loop step;
  - the order of `History.editions` in a fork.
- Fix: one sentence for each in § Determinism.

**27. The date rules contradict each other and leave out the range.** *(run)*
- L381: "A date is written as `YYYY-MM-DD` or `YYYY-MM-DDThh:mm:ssZ`,"
- L708: "A bare date is midnight UTC, an offset `±HH:MM` converts to UTC,"
- An offset form is outside the first rule and accepted by the second. `0001-01-01T00:00:00+14:00` raises `OverflowError` in Python. Second `60` and hour `24` are not mentioned either.
- Fix: list the three accepted forms once, bound the result to years 0001-9999, and refuse `:60` and `24:`.

**28. `-0` is accepted as an integer and differs between the twins.** *(run)*
- L1642: "An `int` field accepts `-?(0|[1-9][0-9]*)` within ±(2⁵³ − 1), the range both twins hold exactly."
- Python's `int("-0")` is `0`; JavaScript's `Number("-0")` is negative zero, which `Object.is` tells apart from `0`. L705 forbids `-0` only on output.
- Fix: use `0|-?[1-9][0-9]*` for both YAML and JSON integers.

**29. The plan and module map have small ordering and ownership gaps.**
- L1869: "an indented marker line is text and stays in the digest;" This is a Phase 3 acceptance line, but `digest` arrives in Phase 6 (L1902).
- `Registry`, `Entity`, `Mention`, `names_in`, `View`, `served` and `UnicodeInputError` have no owner in the module table (L246-263). The registry is accepted in Phase 5 (L1900) but no phase lists it as a deliverable.
- An inline stage pipeline (L1316) has no `id`, while an attestation records "the pipeline's id" (L1230).
- L1743: "**The Python floor is 3.11**" but `pyproject.toml` says `requires-python = ">=3.12"`. The manifest explains why, yet a consumer on 3.11 still cannot install the package, and no acceptance line tests the floor.
- L1745: "The public surface is `alatyr.__all__` plus the module-level functions above;" but L284 says the root re-exports nothing.
- Fix: move the digest clause to Phase 6, assign the types to modules, define the inline id (for example `<workflow>/<stage>`), and correct the last two statements.

**30. Two edges at the outer surface: the first commit and the HTML explorer.**
- L1495: "commit: `git rev-parse HEAD`" *(run)*: in a repository with no commits this exits 128, so the gate cannot make the first commit. Fix: refuse with a clear typed error, or define an empty value for an unborn head and commit without a parent.
- L1588: "one self-contained file, the graph as embedded JSON and inline script, no network" (from the text, not run): canonical JSON leaves `<` as it is, so if the explorer embeds that form, a label containing `</script>` ends the script block, and the rest of the label is read as HTML. Fix: write `<` as `\u003c` in the embedded copy, and add a case.

### What holds up

- **Single-pipeline gating.** Within one run, "action steps only", "`CLOSED` needs closed predecessors" and "a loop is evaluated before the walk" fit together. I found no way to reach the write in A.1 with a missing, stale or failed check. The states are disjoint and each is reachable.
- **The commit guard itself.** `write-tree`, `commit-tree` and `update-ref` with an old value do commit the verified tree on the verified parent. Findings 11 and 12 are about state outside those values.
- **One call to decide and write.** `write_gate.write` closes the gap between a preview and the write, and its limits are stated honestly.
- **Binding choices.** Tests on `tree` and the review on `change` are right, and neither depends on the commit being created.
- **Stage scoping of observed evidence.** The `stage` key does stop an `OBSERVED` pass from crossing between stages.
- **Graph building.** Resolving before checking, rejecting every conflicting declaration, and creating gaps only from accepted edges make the result independent of declaration order.
- **Views.** Filtering before traversal, with the unresolved edge decided before its gap node, is not circular, and I found no leak in the calls that take a view.
- **Conditions.** Treating "unset" and "unnamed value" as one branch is correct for `in` and `not`. Six keys with one named value each do give 64 branches.
- **Determinism of graph answers.** Kahn's algorithm with the smallest id, the smallest shortest path, and one canonical cycle per component are well defined. The smallest node of a cyclic component always lies on a cycle.
- **Digest framing.** Length-prefixed frames are unambiguous, and an unlisted marker cannot hide text.
- **Fences in lists.** A column-1 fence does end an open list item in CommonMark, as claimed *(run)*.
- **Standard library only.** I found nothing in the design that needs a dependency. Canonical JSON needs a small string writer, because `json.dumps` uses short escapes such as `\n`. The lexical integer check can use the `parse_int` and `parse_float` hooks.
- **Repository state.** `src/` and `tests/` are an empty package with an import test, `dependencies = []` matches the design, and I found no contradiction beyond the Python floor in finding 29.

---

## 8. Comparison of sections 4 to 7

Section 4 reviewed the earlier commit `0522048`; sections 5 to 7 reviewed `d26fadb`. A cell holds the
finding's number in its section, `M` marking a major finding of section 4; `—` means not found.

| Problem | §4 codex, round 3 | §5 Opus 5.5 | §6 codex, round 4 | §7 Opus 5.6 |
|---|---|---|---|---|
| A stage writes on a commit its upstream never checked | — | 1 | 1, 2 | 1 |
| No fix after a failed CI, or no second delivery | — | 3 (CI only) | — | 2 |
| A root stage without `binds` | — | 4 | 3 | 9 |
| A fork or a join of stages never completes | — | — | 1 | 8 |
| A check beside the write does not hold the write | — | — | — | 7 |
| A new run lifts a loop's exhaustion | — | 2 | — | 5 |
| A `resume` can be recorded early | — | — | 6 | 24 |
| `repeats`: which kind of evidence closes the name | — | 27 (partly) | — | 3 |
| `Written` names a foreign commit or comes from another stage | M3 | — | 4, 5 | 6 (commit) |
| The commit lands on another branch | — | — | 14 | 11 |
| A merge is recorded without its second parent | — | — | — | 11 |
| Tests run on something other than the staged content | M5 | — | 15 | 12 |
| An indented closing fence | — | 22 | — | 14 |
| An indented opening fence | — | — | 8 | — |
| Dangling prose citations are hidden | M9 | — | 7 | — |
| The branch limit and the error of `order` | M8 | 10, 11 | 17 | 21 |
| A gap at the source end of an edge | M11 | — | — | — |
| Aliases | M12 | 17 | — | 22 |
| JSON forms, the corpus, the pipeline digest | M13, M18 | 7, 8 | 21 | 17, 18 |
| The table of typed errors | M18 | 10 | 22 | 21 |
| YAML: `#` in block scalars, `emit` | — | 13, 14 | 19, 20 | 4, 19 |
| `versioning` without a view | M10 | 16 | 16 | 16 |
| Dates | M13 | 20 | 18 | 27 |
| `</script>` in the explorer | M21 | 24 | — | 30 |
| A runner repeats a write | — | 19 | — | 10 |
| Two workflows with a stage of one name | M4 | — | 10 | — |
| The Unicode version | — | 12 | 23 | — |

**Checked by running**, in temporary repositories with git 2.53 and a model of the stage rules:

- after a switch to another branch at the same commit, `git update-ref HEAD` moves that other branch,
  while an update of the verified ref by its name does not;
- a commit made during an unfinished merge has one parent and leaves `MERGE_HEAD` in place;
- an unstaged `.gitattributes` and a smudge filter both change the files `checkout-index --prefix`
  writes. With `GIT_WORK_TREE` set to the destination the attributes come from the tree, and the
  filter still runs;
- matching attestations by run lets the linear-chain scenarios pass, a fix after a failed CI and a
  second delivery included; a fork with a write needs a compile error.

**Ranked lower than the reviewer did:** §6 finding 9 is a fix of one example; §6 findings 11 and 26
concern wording only, as the state rules already give the answer; the two Python floors of §6 finding 25
are deliberate and explained in `pyproject.toml`.
