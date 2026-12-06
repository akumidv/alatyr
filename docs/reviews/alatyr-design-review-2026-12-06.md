# Design review of `docs/design/alatyr.md`

**Date:** 2026-12-06
**Subject:** `docs/design/alatyr.md` (commit `fa00d95 design init`)
**Reviewers:** Claude (Opus 5.5) and codex-cli 0.174.0 (`codex exec --sandbox read-only`). The reviews were independent: codex got only the document, not Claude's findings.

## Contents

1. [Claude review (consolidated)](#1-claude-review-consolidated): Claude's own review merged with the codex findings; each item says who found it.
2. [Codex review (as is)](#2-codex-review-as-is): the original codex report, unedited apart from translation.
3. [Codex review, round 2 (as is)](#3-codex-review-round-2-2026-12-08-as-is): the second codex run over the revised design, unedited apart from translation.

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

## 3. Codex review, round 2 (2026-12-06, as is)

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
