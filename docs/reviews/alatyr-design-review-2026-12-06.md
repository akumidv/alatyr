# Design review of `docs/design/alatyr.md`

**Date:** 2026-12-06
**Subject:** `docs/design/alatyr.md` (commit `fa00d95 design init`)
**Reviewers:** Claude (Opus 5.5) and codex-cli 0.174.0 (`codex exec --sandbox read-only`). The reviews were independent: codex got only the document, not Claude's findings.

## Contents

1. [Claude review (consolidated)](#1-claude-review-consolidated): Claude's own review merged with the codex findings; each item says who found it.
2. [Codex review (as is)](#2-codex-review-as-is): the original codex report, unedited apart from translation.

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
