# alatyr — a graph of declared links, judged by evidence

**Status:** Draft for review. Every choice under [§ Decided](#decided) was made by the owner.
The `D-ALATYR-*` decisions after D-ALATYR-PUBLISH answer the
[design review of 2026-12-06](../reviews/alatyr-design-review-2026-12-06.md) and the questions raised
while deciding them, on 2026-12-08. D-ALATYR-WRITE-ALLOW through D-ALATYR-LOOP-STOP answer the blocking
findings of its second round, and D-ALATYR-EVIDENCE-POLICY through D-ALATYR-SEQ its major findings
2 to 6, D-ALATYR-IMPORTS through D-ALATYR-VERSION-RESULTS its major findings 7 to 11, and
D-ALATYR-STAMP-DIGESTS through D-ALATYR-BRANCHES its major findings 12 to 16, on 2026-12-09, and
D-ALATYR-FENCES through D-ALATYR-EDGE-TEXT its major findings 17 to 19, and D-ALATYR-BODY-FENCE a
question raised while deciding them, on 2026-12-11. Every
finding of the second round is decided. D-ALATYR-ACTION-OPEN through D-ALATYR-STAGE-SCOPE answer the
blocking findings of the third round, D-ALATYR-EXHAUST-HOLD through D-ALATYR-UNICODE-INPUT its major
findings 6, 7, 17, 18 and 20, D-ALATYR-PLAN-ORDER the order of the plan, and D-ALATYR-WRITE-DISPATCH
through D-ALATYR-FENCE-COLUMN its major findings 1, 2, 5, 15 and 16, on 2026-12-25.
D-ALATYR-STAGE-RUN through D-ALATYR-HTML-EMBED answer the main findings of the reviews of 2026-12-25
([compared](../reviews/alatyr-design-review-2026-12-06.md#8-comparison-of-sections-4-to-7)), on
2026-12-28, and D-ALATYR-YAML-GRAMMAR through D-ALATYR-INCLUDE-OVERLAP their other findings, on the
same day. D-ALATYR-STAGE-BINDS through D-ALATYR-ORDER-NODES answer an audit of the text after those
edits. No choice is open.

*Alatyr* (Алатырь) is the sacred stone on the island of Buyan: rivers flow from under it, and every
road of the world starts from it. Here the roads are the links between what a project already has —
specifications, decisions, designs, tests, code, the steps of a pipeline. alatyr holds those links as
data, checks them, says which road leads where, and judges the state of each node from evidence the
caller supplies.

## Contents

1. [What it is](#what-it-is)
2. [Decided](#decided)
3. [Consumers and the consumption model](#consumers-and-the-consumption-model)
4. [Architecture](#architecture)
5. [Data model](#data-model)
6. [Building a graph](#building-a-graph)
7. [Queries](#queries)
8. [Evidence and derived state](#evidence-and-derived-state)
9. [The pipeline module](#the-pipeline-module)
10. [Domains and adapters](#domains-and-adapters)
11. [Rendering and reports](#rendering-and-reports)
12. [The data format](#the-data-format)
13. [Packaging](#packaging)
14. [Plan](#plan)
15. [Not in scope](#not-in-scope)
16. [Rejected alternatives](#rejected-alternatives)
17. [Appendix: use cases over the core](#appendix-use-cases-over-the-core)

## What it is

A **standard-library-only** Python package (a JavaScript twin follows) that:

- **declares a graph as data** — typed nodes, typed edges, and an *ontology* that says which kinds a
  relation may join, which origins it accepts and which way a change travels along it;
- **checks it** — unresolved references, orphans, cycles where a relation must be acyclic, edges a
  relation does not allow;
- **answers questions over it** — order, reachability as impact and as provenance, the shortest path,
  the neighbourhood of a node as a card — with one deterministic answer per question;
- **judges state from evidence** — a pipeline step is closed, open, blocked or exhausted; a reviewed
  node is verified, changed after review, basis-changed, evidence-changed or a draft. Both are derived
  from evidence bound to a value the consumer names — a content digest, a revision, a snapshot —
  never from a status someone typed;
- **declares a pipeline as data** — steps, roles, instructions, predecessors, bounded loops, the
  evidence that closes a step and the outward writes it allows — and answers *check*, *may_write*,
  *next_steps*, *tree* and *render* over it;
- **renders** prose, reports, node cards and stable dumps from the same data, so a rule lives once.

alatyr is **an abstract engine with use cases built over it** (D-ALATYR-ENGINE, D-ALATYR-LAYERS),
in three layers:

1. **The core** links entities and judges their state. It holds no domain: kind and relation names,
   binding kinds and values, evidence names, outcomes, roles and write names are opaque strings the
   caller defines. alatyr compares these strings and never interprets them.
2. **Domains** build a typical task over the core. Each domain is a folder-module with a general,
   abstract implementation: `pipeline` (passing steps under gates) and `binding` (the current values
   of bound state and a write guarded on them).
3. **Adapters** live inside their domain, in `<domain>/adapters/`. They are named by the tool they
   know (`binding/adapters/git`) or by the usage model they implement (`pipeline/adapters/write_gate`),
   never by a product (§ [Domains and adapters](#domains-and-adapters)).

The core and the domains **run nothing**, do **no I/O**, make **no model call** and **keep no
state**: the caller passes declarations, evidence providers and the run's context, and gets typed
answers back. A tool adapter is the only code that touches the outside world, and only its own tool. A consumer's own business logic — akmon's traceability, azvedi's study plan — stays in
the consumer, built on whichever layer fits
(§ [Appendix: use cases](#appendix-use-cases-over-the-core)).

### Why

- A rule written once as data, with its prose generated, cannot drift from the hooks and checks that
  enforce it. Today a pipeline in prose and the hook that enforces it are two owners of one rule.
- A step closes on evidence, not on an agent's record about itself: a record an agent writes about its
  own work adds no trust.
- Links between documents, tests and code are today found by text search. A graph built from the
  declarations answers "what approved this specification", "which tests cover this requirement" and
  "what refers to this function" in one query, with no search and fewer tokens, and shows every place
  a change has to reach.

## Decided

| Code | Decision |
|---|---|
| D-ENGINE-CONSUMERS (a) | One core for several consumers. The **core** and the **pipeline module** are in the package; each consumer keeps its own ontology and its own extractors (pipelines and traceability stay in akmon, the study plan in azvedi). |
| D-ENGINE-TRUNK (b) | The first result is the core plus one pipeline — a pre-commit pipeline as data, rendered to prose, with `check` and `next_steps` answering from fake providers. |
| D-ENGINE-IDS (a) | A host that builds a traceability graph makes its links machine-readable: an explicit, parsed approval header in a specification, and prose citations extracted and checked for dangling targets. This binds the host, not alatyr. |
| D-ENGINE-PRIOR (a) | alatyr is written from scratch. It is developed for the needs of its two open-source consumers, akmon and azvedi, and its core is also shaped by a potential knowledge-graph use (§ [Consumers](#consumers-and-the-consumption-model)); no code is copied and no earlier project is a dependency. |
| D-ENGINE-RENDER (a) | General forms — dump, findings report, node card, pipeline prose, an HTML explorer — are rendered by the package. Where and how they land in a host's files, and the host's own conventions, belong to the host's adapter. A generated region is excluded from its document's digest, and the host checks that the region equals the render. |
| D-ENGINE-NAME | The package is `alatyr`. |
| D-ENGINE-FORMAT | Declarations are written in **YAML**: a hierarchy reads better than TOML for a person. |
| D-ENGINE-TWIN | Python first; a JavaScript twin in a second pass, held to one conformance corpus (§ [Packaging](#packaging)). |
| D-ALATYR-YAML (a) | YAML is read by alatyr's own loader for a strict subset, with no dependency; every scalar is read as a string and the schema types it (§ [The data format](#the-data-format)). |
| D-ALATYR-YAML-SUBPACKAGE | The loader is a **self-contained subpackage**, `alatyr/yamlsub/`, that imports nothing from the rest of alatyr, so akmon and azvedi import it directly for their own files (§ [The data format](#the-data-format)). |
| D-ALATYR-PYFLOOR | The Python floor is **3.11**. |
| D-ALATYR-ORIGINS | The origin lattice is `proposed < computed < inferred < source < author`; queries and gates read edges at `source` and above by default (§ [Data model](#data-model)). |
| D-ALATYR-MARKERS | A generated region is `<!-- alatyr:begin <id> -->` … `<!-- alatyr:end <id> -->` (§ [Rendering and reports](#rendering-and-reports)). |
| D-ALATYR-STAMPS | A consumer stores its stamps where it chooses; alatyr defines the record shape and its YAML form. |
| D-ALATYR-PUBLISH | Not published to a registry for now; consumers take it from its GitHub repository by a pinned tag. PyPI and npm under `alatyr` are a later step. |
| D-ALATYR-ENGINE | alatyr is an abstract engine for linking entities and controlling how they are passed. The core and its implementation are abstract: every domain name — kinds, relations, binding kinds, evidence names, outcomes, roles, writes — is an opaque string to them. Consumers implement their business logic themselves. |
| D-ALATYR-LAYERS | Typical tasks and domains are built **over** the abstract core, never into it. A domain is a folder-module (`pipeline`, `binding`) with a general implementation inside. Its adapters sit in `<domain>/adapters/`, named by the tool they know (`binding/adapters/git`) or by the usage model they implement (`pipeline/adapters/write_gate`), never by a consumer product. Imports go one way: adapter → its domain → core, plus the domain edges D-ALATYR-IMPORTS lists (§ [Architecture](#architecture)). |
| D-ALATYR-CLOSED | A step is closed only when its own requirements hold and every predecessor is closed. One evaluator serves `check`, `may_write`, `next_steps` and `tree`. It runs iteratively in topological order, each step once, so it has no recursion depth. Compilation guarantees the steps form a DAG (a cycle outside a loop is an error, and a loop's back edge is not followed), and the evaluator refuses a graph with a cycle as a defect. The graph work stays in alatyr: evidence producers do not chain-hash their predecessors (§ [Step state](#step-state)). |
| D-ALATYR-WRITE-BINDING | A requirement that gates a write binds to a value that exists **before** the write — the state the write makes durable — never to a value the write creates. The `binding` domain guards the write on exactly that value, and `binding/adapters/git` does it for git (§ [The pipeline module](#the-pipeline-module), § [Domains and adapters](#domains-and-adapters)). |
| D-ALATYR-EVIDENCE-ORDER | Evidence carries its scope (D-ALATYR-EVIDENCE-POLICY) and the provider's sequence number. For one requirement the **latest** matching record decides, so a later failing outcome voids an earlier passing one. Every `closes_by` requirement must hold, binding kind included (§ [Evidence and derived state](#evidence-and-derived-state)). |
| D-ALATYR-SNAPSHOT | One decision reads one snapshot: the context's bindings are fixed for the call, each provider is read once, and the verdict names the bindings it was decided on. The consumer's adapter writes on exactly those bindings or asks again. |
| D-ALATYR-LOOP | A loop counts **failing attempts within the run**. A failing verdict reopens the loop's span at that binding, so a new round needs a changed binding. Exhaustion returns a typed hand-off (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-ONTOLOGY | The ontology gains `any`, explicit `pairs`, `change: forward \| backward` and `gates`. An edge reads `source relation target`, and `order` puts the target first (§ [The ontology](#the-ontology)). |
| D-ALATYR-GAP | The `gap/` id space and the kind `gap` are reserved. An edge to an unresolved reference is kept but satisfies nothing; the ontology is checked on its known end. A `PROPOSED` edge to an unknown id, and an edge with no known end, are rejected (§ [Data model](#data-model)). |
| D-ALATYR-SUPPORT-ORIGIN | Origin is recorded per support; an edge's origin is its strongest support's. Every declaration is validated alone before merging. |
| D-ALATYR-CANONICAL | `attrs` is a sorted tuple of pairs, and `condition` a sorted tuple of clauses with sorted values. A graph holds its ontology. Every answer is deterministic: code-point order, Kahn's algorithm with the smallest id first, the lexicographically smallest shortest path, a cycle reported as a component plus one canonical cycle (§ [Determinism](#determinism)). |
| D-ALATYR-VIEW | Every query reads a `View(trust, when, at, scopes)`: one value that filters the graph **before** traversal. A hidden node or edge is removed first, so no path, card or reach leaks it. This replaces separate `trust`/`when` parameters on each query (§ [Views](#views)). |
| D-ALATYR-SCOPE | A node and an edge may carry a `scope`. A view serves only the scopes it names, and an empty scope is public. An edge is served only when it and both its ends are served. |
| D-ALATYR-VALIDITY | An edge may carry `valid_from`/`valid_to` (ISO 8601, UTC). Both are part of the edge key, so one claim can hold over several periods. A view with `at` serves only edges valid at that moment. |
| D-ALATYR-REGISTRY | An optional `Registry` of entities with aliases. Build resolves an edge end that is not a node id by an **exact** alias match. An ambiguous alias is a rejection, and no match is a gap. `names_in(text, registry)` finds exact mentions in plain text for an extractor; it knows no document format (§ [Registry](#registry)). |
| D-ALATYR-SUPPORT-DETAIL | A support gains `span` (where in the location) and `version` (which version of the material). An edge gains `attrs`, which are outside its key; declarations of one key with different `attrs` are an `edge-conflict`. |
| D-ALATYR-CONDITIONS | A condition is a conjunction of clauses, one per key; a clause is `in` or `not` over a set of values, and a single value is a set of one. An unset key fails `in` and passes `not`. `when` defaults to no key set, and `ALL` takes every edge. `cycles` checks every branch, enumerating only inside cyclic components; `trust` is never below `COMPUTED`, and proposals have their own query (§ [Conditions](#conditions)). |
| D-ALATYR-NODE-VALIDITY | A node may carry `valid_from`/`valid_to` too, outside its key (the id is the key). A view with `at` serves a node only while it is valid, and an edge only while it and both its ends are. |
| D-ALATYR-VERSIONS | Versions are not a field of a node: a support's `version` records the material's revision, `query.diff` compares two builds, and editions of one entity are nodes joined by a relation the consumer declares. A `versioning` domain over the core answers history, the current edition and the graph as of a revision (§ [Validity and versions](#validity-and-versions)). |
| D-ALATYR-BINDING | The `binding` domain gives `Source` (reads the current values of the binding kinds it owns), `context` (one snapshot from several sources) and `guarded` (re-reads, compares with the verdict's bindings, then writes, or refuses with `Moved`). `binding/adapters/git` is a `Source` for `tree`, `commit` and `change` (the pair of both) and makes a commit on exactly the verified tree with compare-and-swap on `HEAD`. `pipeline/adapters/write_gate` is the usage model "ask before an outward write, then write guarded" (§ [Domains and adapters](#domains-and-adapters)). |
| D-ALATYR-STAGE | A pipeline is one stage. A hand-off between stages reads only independent evidence; `repeats` names what a later stage checks again, validated at compile time. |
| D-ALATYR-STAMP | A stamp records its basis as relation, direction and an `id → digest` map, plus the relations it was taken over. The latest stamp counts. The derived states have a fixed precedence (§ [Stamps](#stamps-and-derived-states)). |
| D-ALATYR-DIGEST | `d1` has a defined byte format. Markers are recognised only as whole lines outside code fences. Only region ids the host allows are removed; any other marker is an error (§ [Digest](#digest)). |
| D-ALATYR-YAML-STRICT | Flow collections hold scalars only, and the example is rewritten in block form. Duplicate keys and empty values are refused. Chomping is limited to `|`, `|-`, `>` and `>-`. Integers are bounded to ±(2⁵³ − 1). `parse` returns positions by path, and `Field` describes records (§ [The data format](#the-data-format)). |
| D-ALATYR-VERSIONING | The `versioning` domain: a `Scheme` (the consumer's supersedes relation, the revision attr, the revision order), `history`, `current` and `as_of`. Revisions are opaque and ordered by the consumer; a fork is a finding (§ [The `versioning` domain](#the-versioning-domain)). |
| D-ALATYR-COMPOSITION | Pipelines are composed two ways. `include` reuses a fragment of steps inside one stage, expanded at compile time. The `workflow` domain is a graph of stages, each a pipeline; on its edges only an `INDEPENDENT` attestation that the upstream stage closed is read, and `attest` builds that record (§ [Composition](#composition), § [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-WRITE-ALLOW | Only an action step (no `closes_by`) may declare `writes`, and it allows them when every predecessor is `CLOSED`. A step with `closes_by` and `writes` is a compile error, so no write runs before the checks that gate it have passed (§ [The pipeline module](#the-pipeline-module)). |
| D-ALATYR-WRITE-OP | A write is performed on the whole snapshot it was decided on. The guarded write re-reads **every** source of the snapshot, refuses with `Moved` if any value differs, and hands the operation the verdict's bindings. It returns a `Written` record with the bindings before and after the write. In git, a staged-diff review binds to `change`, the pair of the head commit and the staged tree. The guarantee is `commit` with compare-and-swap; `check_index` is only a preliminary check for a hook (§ [The `binding` domain](#the-binding-domain), § [A.1](#a1-a-pre-commit-pipeline)). |
| D-ALATYR-STAGE-GATE | Inside a workflow, a write is asked through `workflow.may_write`: the stage must be `OPEN` (every upstream stage `CLOSED` at the current snapshot), and then the stage's pipeline answers. A stage is `CLOSED` only when its attestation holds and every upstream stage is `CLOSED`. `workflow/adapters/write_gate` is the usage model for it (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-ATTEST | `attest` evaluates the stage itself on the snapshot the write was decided on. The attestation records the pipeline id and the digest of its compiled form, the stage, the scope (run and session), the issuer, and the bindings before and after the stage's writes. The next stage binds to the value **after** the write. A workflow counts an attestation only if its pipeline, digest, stage and issuer match the declaration (§ [Calls](#calls), § [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-LOOP-STOP | Loop state is computed before the walk. A step in the span of an exhausted loop that is not `CLOSED` is `EXHAUSTED`, ahead of `BLOCKED` and `OPEN`, so the last failure returns a `Handoff` and offers no round. A binding value at which the loop step failed in the run is spent: no later record at it closes a span step. Only an `INDEPENDENT` `resume` record from the loop's `on_exhausted` party grants more rounds (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-EVIDENCE-POLICY | The core holds the evidence record, the requirement and their matching under a **policy passed in as data**, with no default. A record carries a `scope` (pairs such as run and session) in place of fixed `run`/`session` fields; a `Context` carries the bindings and the current scope; a `Policy` names, per evidence kind, the scope keys a record must share with the context. `pipeline` declares its policy, and `workflow` owns the hand-off rules (§ [Evidence and derived state](#evidence-and-derived-state)). |
| D-ALATYR-OBSERVED-SCOPE | In a pipeline, `OBSERVED` evidence counts only within the same run **and** session. A name in `repeats` is closed only by a record of the current run, of either kind. A requirement may name `issuers`; then only records by them count, and an `INDEPENDENT` record of an earlier run counts at the same binding value (§ [Stages and `repeats`](#stages-and-repeats)). |
| D-ALATYR-INCLUDE-EVIDENCE | An `include` may remap the fragment's binding kinds (`binds: {content: front_tree}`). Instances share evidence names and differ by what they bind, so one instance's record does not close another's step. Two instances of one fragment with the same remapping are a `duplicate-include` compile error (§ [Composition](#composition)). |
| D-ALATYR-LOOP-SPAN | A loop's span is every step reachable from `back_to` from which the loop step is reachable, both included. An attempt is a distinct binding value at which the loop's `on` requirement failed in the run (`on` is required when the loop step has several requirements). Spans of two loops may not overlap, and `rounds` is an integer from 1 to 100 (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-SEQ | `seq` is an integer from 0 to 2⁵³ − 1, unique per evidence name (per node for stamps). Two different records with one `seq` raise `EvidenceConflict`; identical ones collapse. A reader refuses a `seq` outside the range, which also catches a value a JS `Number` rounded (§ [Evidence and derived state](#evidence-and-derived-state)). |
| D-ALATYR-IMPORTS | `Written` is a core value type in `model`, so `pipeline` depends on the core alone and the only edge between domains is `workflow → pipeline`. The isolation test holds the allowed edges as an explicit list, forbids `subprocess`, `socket`, `os`, `pathlib`, `shutil`, `tempfile` and `open` outside tool adapters, and imports `alatyr.yamlsub` in a clean process to check that nothing else of alatyr loads. The root `alatyr/__init__.py` re-exports nothing. I/O inside a callback the caller passes is the caller's (§ [Architecture](#architecture)). |
| D-ALATYR-RESOLVE-FIRST | Build resolves both ends of every edge — node id, then exact registry alias — **before** any check, then checks kinds, origins and unknown ends on the resolved ends. A gap is created only for a declaration that passed. A rejection names the written reference and what it resolved to (§ [Building a graph](#building-a-graph)). |
| D-ALATYR-VIEW-ALL | Every call that reads a graph takes a `view`: the queries, `proposals` (every filter but `trust`), `diff` (on both graphs), `report.card`, `report.dump`, `report.html` and `node_state`. The default `View()` serves public scopes at `SOURCE`, so a forgotten view narrows an export rather than widening it; a full export names its scopes (§ [Views](#views)). |
| D-ALATYR-GAP-VISIBILITY | An unresolved edge is served when it and its known end are; its gap node is served when a served edge points to it. An orphan rule's `trust` can only raise the view's threshold, never lower it (§ [Views](#views), § [The ontology](#the-ontology)). |
| D-ALATYR-VERSION-RESULTS | `as_of` removes only the editions after the revision, with their edges; earlier editions stay as historical nodes, so no edge dangles. `history` returns `History(editions, findings)`, `as_of` returns `Projection(graph, findings)`, and `current` raises `VersionError` with the finding for a forked entity or an edition with no revision (§ [The `versioning` domain](#the-versioning-domain)). |
| D-ALATYR-STAMP-DIGESTS | `node_state` takes node digests and material digests as two maps. A missing digest of the stamped node raises `DigestMissing`; a missing digest of a basis neighbour is `basis-changed` with the reason `digest-missing`. The basis is every edge the view serves over the stamp's `over`, unresolved ones included, a gap entering with an empty digest (§ [Stamps](#stamps-and-derived-states)). |
| D-ALATYR-CANONICAL-BYTES | Supports sort by every field and identical ones collapse; a card shows the first. Findings sort by severity, code, subject, location and message. Canonical JSON: keys by code point, no whitespace, UTF-8 without BOM, only the quote, the backslash and U+0000–U+001F escaped (the controls as lowercase `\u00xx`), integers only and no `-0`, one record per line, each ending in `\n`. Dates normalise at load to `YYYY-MM-DDTHH:MM:SSZ`: a bare date is midnight UTC, an offset converts to UTC, fractional seconds are refused (§ [Determinism](#determinism)). |
| D-ALATYR-YAML-UNICODE | A `yamlsub` mapping is ordered: a `dict` in Python, a `Map` in JS, compared as an ordered list of pairs. An escaped surrogate pair is one code point; a lone surrogate is refused. Input is valid UTF-8 without BOM, with `\n` or `\r\n` line breaks. Lines and columns count from 1, columns in code points. Every YAML example of this design is a corpus case (§ [The data format](#the-data-format)). |
| D-ALATYR-NAMES-IN | `names_in` normalises by segments (a base character with its combining marks), lets a match start and end only on a segment boundary, and returns half-open code-point offsets into the **source** text. A letter is Unicode category `L*`, a digit `N*`, and a mark `M*` belongs to the character before it. Matching runs left to right, takes the longest alias at each position and resumes after it. The corpus pins the Unicode version (§ [Registry](#registry)). |
| D-ALATYR-BRANCHES | A key's branch values are each value its clauses name plus one *none of them*, which stands for both unset and an unnamed value. Branches are the product over the component's keys, enumerated in code-point order with *none* last. Over 256 is a `too-many-branches` error: the component is unproven, which fails a gate on an `acyclic` relation as a cycle does, and `order` refuses it (§ [Conditions](#conditions)). |
| D-ALATYR-FENCES | Code fences follow CommonMark, because the documents are written by people and read by Markdown renderers. A fence opens on a line with at most 3 spaces of indent and 3 or more `` ` `` or `~`; the info string of a backtick fence holds no backtick. It closes on a line of the same character, at least as long, with at most 3 spaces of indent and nothing after but spaces or tabs. A longer fence is how a document shows a fence inside an example. An unclosed fence runs to the end of the document: its markers are ignored and its text stays in the digest. A marker is a whole line with at most 3 spaces of indent, no tab and nothing else: exactly `<!-- alatyr:begin <id> -->` or `<!-- alatyr:end <id> -->`; a line that only resembles one is plain text. A region id matches `[A-Za-z0-9][A-Za-z0-9._/-]*` and has at most 128 characters. The digest keeps the begin-marker line with its `\n`. The allowed ids are the parameter `allowed` of `regions`, `replace` and `digest` (§ [Digest](#digest)). |
| D-ALATYR-BODY-FENCE | `replace` parses its result by the same fence and marker rules. A body with an unclosed fence or a marker line is refused with `RegionError` `region-body` and the line within the body, so a body never hides the end marker and the document on disk never breaks; the body is inserted exactly as given (§ [Digest](#digest)). |
| D-ALATYR-HOST-ACCEPT | Phase 1 tests a change to the bound value, not a change to any file: a change that moves the bound value refuses the write, and one that leaves it allows it (in git, a staged change moves `tree` and an unstaged one does not). `regions(text, *, allowed, required=())` raises `RegionError` `region-missing` for a required id the text lacks. The first host's acceptance adds a hand-edited region, the finding `region-stale`, and a deleted mandatory region, `region-missing` (§ [Plan](#plan)). |
| D-ALATYR-CORPUS-FORMAT | A corpus case is `conformance/<case>/case.json` with `inputs` (file names in the case directory) and `steps`, each `{call, args, context: {bindings, scope}, expect}`. `expect` is `{"value": …}` in canonical JSON or `{"error": {"type": …, …fields}}`, compared by type and fields, never by message. A fake source returns a listed sequence of values on successive reads. Inputs are YAML only where they are YAML in real use (§ [Packaging](#packaging)). |
| D-ALATYR-EDGE-TEXT | An edge's key, wherever it is stored or compared (dump, diff, corpus, a finding's subject), is the canonical JSON array `[relation, source, target, condition, valid_from, valid_to]`. The text form is for display only and is never parsed, so no character in an id is reserved (§ [Data model](#data-model)). |
| D-ALATYR-ACTION-OPEN | A step is `CLOSED` only if it has at least one `closes_by` requirement. An action step is therefore never `CLOSED`: it is `OPEN` once its predecessors are `CLOSED`, and `check`, `next_steps` and `may_write` agree on that. An explicit `closes_by: []` is a compile error (§ [Step state](#step-state)). |
| D-ALATYR-HANDOFF-CHAIN | A hand-off is checked once, as a chain. A stage's attestation links to its upstream when its `before` value of the stage's `binds` equals the `after` value of each upstream stage's attestation. Only an attestation no downstream attestation links to is compared with the current snapshot, so a later stage's write does not make an earlier attestation stale. A root stage whose pipeline writes declares `binds` (§ [The `workflow` domain](#the-workflow-domain)). This refines D-ALATYR-STAGE-GATE and D-ALATYR-ATTEST. |
| D-ALATYR-STAGE-WRITE | A stage's pipeline has at most one action step, and that step declares at least one `writes`. `attest` takes exactly one `Written` of that step's writes; a stage without an action step attests with `after` equal to `before`. Every write a stage makes is thus gated by the checks of the snapshot it was decided on (§ [Calls](#calls)). |
| D-ALATYR-STAGE-SCOPE | Inside a workflow the context's scope also holds `stage`, the stage's id, and the pipeline's policy becomes `OBSERVED → (run, session, stage)`; a `repeats` name is closed only by a record of the current run and stage. `workflow.may_write` and `attest` set the key themselves, so an observation in one stage never closes a requirement in another, even with one run, session and binding (§ [Stages and `repeats`](#stages-and-repeats)). |
| D-ALATYR-EXHAUST-HOLD | While a loop is exhausted and not resumed, no step of its span is `CLOSED` at any binding value: each is `EXHAUSTED` with the reason `exhausted`, so a pass at a new value does not open the write the loop gates. Only a `resume` lifts it. This refines D-ALATYR-LOOP-STOP (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-LOOP-ATTEMPT | Requirement names are unique within a step (`duplicate-requirement`). An attempt is a distinct value of the `on` requirement's binding kind holding a record that matches `on` by name, kind, binding kind and issuers, in the current run and, inside a workflow, stage, with an outcome other than `on`'s `outcome`. Session does not filter, so a new session does not unspend a value; `resume` records count by the same run and stage (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-PURE-LAYERS | Outside tool adapters, alatyr imports only `alatyr` and a standard-library allowlist the isolation test holds, and never names the builtins `open`, `exec`, `eval`, `compile` or `__import__`. Imports go adapter → its domain → core, plus the domain edges D-ALATYR-IMPORTS lists. This replaces the denylist of D-ALATYR-IMPORTS (§ [Architecture](#architecture)). |
| D-ALATYR-CORPUS-TYPES | `Field.kind` has no `float`: a consumer that needs a decimal declares a `str` field and converts it. Every integer read from JSON is checked lexically before conversion, so `1.0` and `1e0` are refused by both twins alike. One table of typed errors is the single owner of their types, fields and raising calls, and `Missing.reason` lists the pipeline and workflow reasons (§ [Packaging](#packaging)). |
| D-ALATYR-UNICODE-INPUT | Every string a public core call takes is Unicode scalar values; a lone surrogate raises `UnicodeInputError{path}`. A segment boundary is a position before a character of combining class 0 where NFC of the segment before it, followed by that character, equals that segment's NFC followed by it; `build` and `names_in` both match aliases by NFC over these segments, so conjoining Hangul jamo match the precomposed alias in both (§ [Registry](#registry)). This refines D-ALATYR-NAMES-IN. |
| D-ALATYR-PLAN-ORDER | The plan reaches its first real consumer first: the trunk, then `binding` with the git adapter and the pipeline's `write_gate`, then generated regions, then the host's commit gate. Queries and reports, stamps, composition and versioning, the host's traceability, the JavaScript twin and the second consumer follow (§ [Plan](#plan)). |
| D-ALATYR-WRITE-DISPATCH | A `write_gate` asks and writes in one call: `write` takes one snapshot, asks `may_write` on it, and runs `binding.guarded` with the operation the host registered under the write's name, so the decision is made when the write runs and no verdict or operation can be swapped in. `gate` stays a read-only preview. The workflow's `write` sets `stage` in the scope. `write_gate` is a correctness aid for an honest host, not a security boundary. This replaces `perform` of D-ALATYR-WRITE-OP (§ [`pipeline/adapters/write_gate`](#pipelineadapterswrite_gate)). |
| D-ALATYR-INDEX-RUN | Evidence bound to `tree` is produced on that tree, materialised apart from the working copy by `binding/adapters/git` `checkout_tree`, so a `pass` describes what is committed and not the unstaged edits (§ [`binding/adapters/git`](#bindingadaptersgit)). |
| D-ALATYR-BODY-END | A non-empty body of `replace` ends in `\n`, or `replace` refuses it with `region-body` at the body's last line; an empty body is allowed, and every render ends in `\n`. `RegionError` carries `code`, `line` and `id`; `region-missing` has `line` null and names the first missing id in code-point order, in `regions` and for a `region_id` `replace` does not find (§ [Digest](#digest)). |
| D-ALATYR-FENCE-COLUMN | Fences and markers are recognised at column 1 only, and containers (list items, block quotes) are not parsed: an indented or prefixed fence-like or marker-like line is text. Every such column-1 line also ends an open list item or paragraph in CommonMark, so the scanner agrees with CommonMark on every line it recognises. This replaces the indent rule of D-ALATYR-FENCES (§ [Digest](#digest)). |
| D-ALATYR-STAGE-RUN | Inside a workflow only the attestations of the context's run count. A stage may write when every upstream stage's attestation links and hands on the current value, and no downstream attestation has consumed its own; so `develop` commits a fix after a failed CI, and `release` never writes on a commit CI did not see. Every stage declares `binds`. After a foreign commit past the first hand-off, or a failure of a later stage, delivery starts again as a new run from the root. This replaces the `OPEN` condition of D-ALATYR-STAGE-GATE and refines D-ALATYR-HANDOFF-CHAIN (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-STAGE-SHAPE | A stage whose pipeline writes may not be parallel to another stage with the same `binds`: a compile error. Such stages are put in a row (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-STAGE-CHECKS | In a stage whose pipeline writes, every step with `closes_by` precedes the action step; a check beside the write is a compile error, so no write lands while a check of its stage is open (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-RUN-UNIT | A run is one delivery: without a workflow, up to the write; with one, the whole chain of stages. A loop's attempts count within the run, and a value that failed stays spent in every run. After exhaustion only the `on_exhausted` party starts a new run, which the host enforces. This refines D-ALATYR-LOOP, D-ALATYR-LOOP-STOP and D-ALATYR-EXHAUST-HOLD (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-RESUME-BIND | A `resume` record is bound to the value at which the loop exhausted and lifts that one exhaustion, once; a record at any other value grants nothing. Attempts are ordered by the `seq` of each value's first failure. This replaces the count of resumes in D-ALATYR-LOOP-STOP (§ [Bounded loops](#bounded-loops)). |
| D-ALATYR-REPEATS-KIND | `repeats` only adds the current run, and inside a workflow the current stage, to what a record must share; the requirement's kind, issuers and session rule hold as for any other. This replaces "of either kind" in D-ALATYR-OBSERVED-SCOPE (§ [Stages and `repeats`](#stages-and-repeats)). |
| D-ALATYR-WRITE-RESULT | A write operation returns `Produced(result, moved)`, the new values of the bindings it changed. `Written.after` is `before` updated by `moved`, and the sources read again after the write are kept apart in `observed`, so a change by someone else is never credited to the write. `Written` also carries the scope and the digest of the pipeline that allowed it, and `attest` checks both. This refines D-ALATYR-WRITE-OP and D-ALATYR-ATTEST (§ [The `binding` domain](#the-binding-domain)). |
| D-ALATYR-GIT-REF | The git snapshot gains `ref`, the full name of the checked-out branch, and `commit` moves that ref by name, so a switch to another branch at the same commit never sends the commit there. `commit` and `check_index` refuse during an unfinished merge, cherry-pick or rebase (§ [`binding/adapters/git`](#bindingadaptersgit)). |
| D-ALATYR-FENCE-CLOSE | A fence opened at column 1 closes on a line indented by at most 3 spaces, as in CommonMark. An indented opening fence stays text and is listed as unsupported. This refines D-ALATYR-FENCE-COLUMN (§ [Digest](#digest)). |
| D-ALATYR-BRANCH-LIMIT | `order` counts a component's branches as `cycles` does, over the component's edges before the `when` filter, and raises `BranchLimitError{relation, component}` over the limit, even when the chosen branch alone is acyclic. This refines D-ALATYR-BRANCHES (§ [Conditions](#conditions)). |
| D-ALATYR-CITE-TRUST | A host that gates on prose citations asks `dangling` with `View(trust=INFERRED)` and keeps the `cites` edges of the answer; its other `dangling` findings read at `SOURCE` (§ [A.2](#a2-traceability)). |
| D-ALATYR-GAP-ENDS | Build merges edges first and then makes gaps, at either end of an edge, so a gap never stands without its edge (§ [Building a graph](#building-a-graph)). |
| D-ALATYR-ALIAS-CHECK | `build` and `names_in` check the registry's aliases for ambiguity after NFC, the implicit ids included, and raise `CompileError` with the finding `alias-ambiguous`. A reference to an entity with no declared node becomes a gap named by the entity's id (§ [Registry](#registry)). |
| D-ALATYR-KEY-WIRE | In JSON an edge's key is an array and a clause is `[key, op, [values]]`; a finding's `subject` is a node id or an `EdgeKey`. One grammar covers every date: a bare date, or a time with `Z` or `±hh:mm`, years 0001 to 9999, no `24:` and no `:60`. `build` rejects a bad date as `bad-date`, and a call that takes a view raises `DateError{path, value}` (§ [Determinism](#determinism)). |
| D-ALATYR-HTML-EMBED | The explorer embeds its data in `<script type="application/json">` with `<`, `>` and `&` written as `\u003c`, `\u003e` and `\u0026`, so no label ends the element or runs (§ [Rendering and reports](#rendering-and-reports)). |
| D-ALATYR-YAML-GRAMMAR | The subset refuses a plain or quoted scalar over several lines, a flow collection over several lines, a trailing comma, a document marker (`---`, `...`) and a mapping inside a flow sequence (`[a: b]`). It accepts a sequence at the same indent as its key (§ [The data format](#the-data-format)). |
| D-ALATYR-EMIT-QUOTE | `emit` chooses a scalar's form by a written rule: a block scalar only where it reads back without an indentation indicator, a plain scalar only for a narrow set of characters, and double quotes otherwise. This replaces "quotes only where a plain scalar would not read back" (§ [The subpackage `alatyr.yamlsub`](#the-subpackage-alatyryamlsub)). |
| D-ALATYR-LOAD-ERRORS | `yamlsub.parse` raises `SubsetError` for the syntax. The `load` of a pipeline, a workflow and an ontology raises `CompileError` for everything after it, wrong types and unknown fields included, with every finding and its position. `typed` called directly raises `SubsetError` (§ [Packaging](#packaging)). |
| D-ALATYR-CALL-ERRORS | A call refused for its arguments raises one type, `CallRefused{call, reason, value}`, with a table of reasons (§ [Packaging](#packaging)). |
| D-ALATYR-MISSING-REASON | An unmet requirement is explained by filters applied in turn: name, kind, binding, issuer, scope, outcome. The reason is the first filter that leaves no record; `exhausted` and then `reopened` come ahead of them (§ [Evidence and derived state](#evidence-and-derived-state)). |
| D-ALATYR-PROVIDER-ALL | A provider returns every record of the name it is asked for, whatever its binding value or scope; alatyr filters. A pipeline with a loop needs a provider for `loop:<step id>`, or the call raises `ProviderMissing` (§ [Evidence and derived state](#evidence-and-derived-state)). |
| D-ALATYR-PIPELINE-DIGEST | A pipeline's digest covers what its decisions depend on: the steps, their order, requirements, writes, loops and `repeats`, with defaults filled in, and not `title`, `role` or `instructions`. The id of an inline pipeline is `<workflow>/<stage>` (§ [Calls](#calls)). |
| D-ALATYR-JSON-FORMS | One rule gives the JSON form of every value: an object with all its fields by name, enums as strings, `Pairs` as an object, an absent value as `null`. A dump lists nodes, then edges (§ [JSON forms](#json-forms)). |
| D-ALATYR-CORPUS-REFS | A corpus case refers to an earlier step's result as `{"$step": n}` and to an input file as `{"$input": name}`; keys that start with `$` are reserved. Usage adapters are in the corpus, tool adapters are not (§ [Packaging](#packaging)). |
| D-ALATYR-FIRST-COMMIT | In a repository with no commit, the git adapter refuses with `GitStateError` `unborn`; the first commit is made by hand (§ [`binding/adapters/git`](#bindingadaptersgit)). |
| D-ALATYR-REPEAT-WRITE | After a successful write a pipeline used alone is finished, and its runner stops; the write is repeated only in a new run. The host keeps this rule, and `next_steps` does not change (§ [Calls](#calls)). |
| D-ALATYR-LINE-ENDS | `regions` and `replace` take both `\n` and `\r\n` as a line end, and `replace` writes the body with the document's line ends. This refines "inserted exactly as given" in D-ALATYR-BODY-FENCE (§ [Digest](#digest)). |
| D-ALATYR-DIGEST-REGIONS | A `Part` has a flag `regions`, off by default; the fence and marker rules apply only to a part that sets it (§ [Digest](#digest)). |
| D-ALATYR-UNICODE-VERSION | The twins promise the same answer only for characters assigned in Unicode 14.0, the version of Python 3.11. A mark, category `M*`, never starts a segment. This replaces the version rule of D-ALATYR-NAMES-IN (§ [Registry](#registry)). |
| D-ALATYR-VIEW-DEFAULT | Every call that reads a graph takes `view: View = View()`, the `versioning` calls included; only `cycles` defaults to `when=ALL`. A subject the view hides is refused exactly as one that does not exist (§ [Views](#views)). |
| D-ALATYR-STAMP-VIEW | A stamp records the `trust`, `when` and `scopes` of the view it was made under, and `node_state` refuses another view. `basis` builds the basis, with one entry per neighbour, relation and direction (§ [Stamps](#stamps-and-derived-states)). |
| D-ALATYR-WORKFLOW-ID | Inside a workflow the scope also holds `workflow`, the workflow's id, and evidence, loops and attestations match on it as they do on `stage`. This refines D-ALATYR-STAGE-SCOPE and D-ALATYR-STAGE-RUN (§ [Stages and `repeats`](#stages-and-repeats)). |
| D-ALATYR-INCLUDE-OVERLAP | Instances of a fragment may share the binding kinds they do not remap, and the evidence bound to them. `duplicate-include` compares the effective maps, so `content: content` equals no remapping (§ [Composition](#composition)). |
| D-ALATYR-STAGE-BINDS | Every stage of a workflow has the same `binds`; two kinds in one workflow are a compile error. A hand-off that carries two values, such as a commit and an image, binds to one composite kind, as `change` is. A chain of mixed kinds let a stage pass on a value of another kind that nothing had checked. This refines D-ALATYR-STAGE-RUN and D-ALATYR-STAGE-SHAPE (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-LAST-LINK | A stage's attestation is the last matching one that links to the chain, so a CI that also attests a later commit does not reopen a finished delivery. This replaces "the last matching one" (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-REF-SCOPE | The git adapter guards the branch from the snapshot to the write. A switch to another branch at the same commit and index before the snapshot is not caught, since the checked content is the same; a pipeline that cares adds a requirement bound to `ref`. This narrows D-ALATYR-GIT-REF (§ [`binding/adapters/git`](#bindingadaptersgit)). |
| D-ALATYR-CONSUMED-REASON | A stage that may not write because the next stage has consumed its attestation answers with the reason `handed-on`, which says that a new run is needed (§ [The `workflow` domain](#the-workflow-domain)). |
| D-ALATYR-ORDER-NODES | `order` lists every served node of a kind the relation joins, nodes with no edge of it included, and no gap (§ [Queries](#queries)). |

The `D-ENGINE-*` codes predate the name `alatyr` (D-ENGINE-NAME) and are kept as recorded. A letter
after a code names the option the owner chose in the decision discussion; the options themselves are
not repeated here.

## Consumers and the consumption model

alatyr is a library with a pure core. Every consumer does the same three things: it **supplies an
ontology** (data), it **extracts declarations** from its own material (its code), and it **passes
evidence providers** (its code). alatyr never parses a consumer's documents.

alatyr is developed for two open-source consumers, **akmon** and **azvedi**, and their needs drive its
surface. A third, potential use shapes the core from the start so it does not grow around the first
two alone: a **typed knowledge graph over a project's knowledge base, served to agents as RAG or
GraphRAG through MCP** — for example over the material an azvedi consumer such as `exam_preparing`
builds.

| Consumer | Nodes | Relations | What it asks |
|---|---|---|---|
| akmon (the first host) — pipelines | steps | `after`, a bounded loop | `check` before a step, `may_write` before an outward write; `next_steps`; `tree`; `render` |
| akmon — traceability | requirement, scenario, decision block, design, specification, test, code symbol, measurement | `approved_by`, `has`, `covered_by`, `cites`, `implements`, `refines`, `modifies` | dangling, orphans, cycles; impact of a change; provenance of a specification; a node card for an agent |
| azvedi — the study plan | study unit, study gap (its own kind `study_gap`; `gap` is reserved) | `requires` (hard, conditional on a goal, role or branch), `recommends` (soft) | order by prerequisites per track; blocking path; changed-after-review and evidence-changed |
| Potential — a knowledge graph over an azvedi consumer's material (e.g. `exam_preparing`), served through MCP | study unit, concept, term, source, gap | relations declared by an ontology, with origin and a quote per inferred support | neighbourhood and node card; path between two nodes; diff between two builds; edges a model proposed, kept apart until acknowledged |

What the knowledge-graph use brings into the core: the ontology as data validated at load, the origin
lattice with a quote required on an inferred support, gap nodes instead of dropped references, one
edge merged from many sources with each source's origin kept, byte-stable dumps, the node card and the
diff of two builds.

```
             ┌──────────────── a consumer ────────────────┐
             │ ontology (YAML)   extractors   providers   │
             └──────┬───────────────┬────────────┬────────┘
                    ▼               ▼            ▼
alatyr:   ontology ─► build ─► graph ─► query / state ─► report / render
                                 ▲
                pipeline (schema → graph, check/may_write/next_steps/tree/render)
```

## Architecture

One package, `alatyr`, in three layers (D-ALATYR-LAYERS). Imports go only downward: adapter → its
domain → core.

```
alatyr/
  yamlsub/                 core: the YAML subset, imports nothing from alatyr
  model.py  regions.py  ontology.py  graph.py  build.py  query.py  evidence.py  report.py   # core
  workflow/                domain: stages of pipelines joined by attested hand-offs
    adapters/
      write_gate/          usage model: a write inside a stage, gated on the stage and its pipeline
  versioning/              domain: editions of one entity, the graph as of a revision
  pipeline/                domain: passing steps under gates
    __init__.py            the general implementation
    adapters/
      write_gate/          usage model: ask before an outward write, then write guarded
  binding/                 domain: current values of bound state, a write guarded on them
    __init__.py            the general implementation
    adapters/
      git/                 tool: git's tree and commit, a commit on a verified tree
```

| Layer | Where | May do I/O |
|---|---|---|
| Core | `alatyr/*.py`, `alatyr/yamlsub/` | no |
| Domains | `alatyr/<domain>/` | no |
| Usage adapters | `alatyr/<domain>/adapters/<usage>/` | no — they compose domains, and the tool they use is passed in |
| Tool adapters | `alatyr/<domain>/adapters/<tool>/` | only their own tool, through the standard library |

| Module | Owns | Imports |
|---|---|---|
| `alatyr.yamlsub` | a **subpackage** (`alatyr/yamlsub/`): the YAML-subset reader and writer and field typing (§ [The data format](#the-data-format)) | standard library only — nothing from `alatyr` |
| `alatyr.model` | frozen value types: `Node`, `Edge`, `Support`, `Origin`, `Pairs`, `EdgeKey`, `Declaration`, `Finding`, `Severity`, `Produced`, `Written`, `CallRefused`, `CompileError`, `UnicodeInputError` | — |
| `alatyr.regions` | the generated-region marker grammar: `Region`, `regions`, `replace`, `RegionError` | — |
| `alatyr.ontology` | `Ontology`, `Kind`, `Relation`, `OrphanRule`; loading and validation | `model`, `yamlsub` |
| `alatyr.graph` | `Graph`: an immutable indexed graph (adjacency both ways, per relation) that holds the ontology it was built with | `model`, `ontology` |
| `alatyr.build` | `build(declarations, ontology) -> Build`: graph plus rejections; `Registry`, `Entity`, `Mention`, `names_in` | `model`, `ontology`, `graph` |
| `alatyr.query` | `View`, `ALL`, `served`; order, cycles, dangling, orphans, reach, path, neighbourhood, blocking, proposals, diff; the result types of § [Queries](#queries); `CycleError`, `BranchLimitError`, `DateError` | `model`, `graph`, `ontology` |
| `alatyr.evidence` | `Evidence`, `EvidenceKind`, `Binding`, `Requirement`, `Provider`, `Context`, `Policy`, `judge`, `EvidenceConflict`, `ProviderMissing`, `Part`, `Judgement`, `digest`, `DigestMissing`, `Stamp`, `basis`, `node_state` | `model`, `graph`, `query`, `regions`, `yamlsub` |
| `alatyr.pipeline` | domain: pipeline schema, `load`, compile to graph, `check`, `may_write`, `next_steps`, `tree`, `attest`, `render`, `Missing`, `PipelineDefect`, `WriteRefused` | core |
| `alatyr.report` | text and JSON for findings, the node card, the stable dump, the rendering of a diff, the HTML explorer | `model`, `graph`, `query`, `regions` |
| `alatyr.workflow` | domain: `load`, `stages`, `next_stages`, `may_write`, `render` | `pipeline`, core |
| `alatyr.versioning` | domain: `Scheme`, `History`, `Projection`, `VersionError`, `history`, `current`, `as_of` | core |
| `alatyr.binding` | domain: `Source`, `context`, `guarded`, `Moved` | core |
| `alatyr.binding.adapters.git` | tool adapter: `GitSource`, `check_index`, `commit`, `checkout_tree`, `GitStateError` | `binding`, core; `subprocess` |
| `alatyr.pipeline.adapters.write_gate` | usage adapter: `gate`, `write` | `pipeline`, `binding`, core |
| `alatyr.workflow.adapters.write_gate` | usage adapter: `gate`, `write` for a write inside a stage | `workflow`, `pipeline`, `binding`, core |

- **Isolation is tested** (D-ALATYR-IMPORTS). A test walks every module's imports with `ast` and
  fails on anything outside the standard library and `alatyr` itself, and on any import of `alatyr`
  from inside `alatyr/yamlsub/`. It also fails when:
  - the core imports a domain;
  - a domain imports another domain along an edge not in the test's explicit list. The list holds
    one edge, `workflow → pipeline`; `workflow` leaves for a package of its own only together with
    `pipeline`;
  - an adapter imports anything but its own domain, the domains that domain may import, `binding`
    (for a usage adapter that guards a write) and the core;
  - an adapter imports another domain's adapter;
  - outside a tool adapter, a module imports anything but `alatyr` and the test's standard-library
    allowlist, or names the builtin `open`, `exec`, `eval`, `compile` or `__import__`
    (D-ALATYR-PURE-LAYERS). The allowlist holds what the core computes with: `__future__`, `abc`,
    `bisect`, `collections`, `dataclasses`, `datetime`, `enum`, `functools`, `hashlib`, `heapq`,
    `html`, `itertools`, `json`, `math`, `operator`, `re`, `typing` and `unicodedata`. An allowlist
    also catches an aliased way to I/O, such as `io.open` or `urllib.request`, that a list of
    forbidden modules misses.

  A second test imports `alatyr.yamlsub` in a fresh interpreter and fails if any `alatyr`
  module but the root package, which Python loads with any subpackage, and the `alatyr.yamlsub` tree
  is then loaded. The root `alatyr/__init__.py` re-exports nothing, so importing a subpackage
  never pulls in the graph; a consumer imports from the module that owns a name.
- **alatyr performs no I/O of its own outside tool adapters.** A provider, a source or a write
  operation the caller passes may do I/O; that I/O is the caller's, and alatyr calls each at most as
  often as § [Evidence and derived state](#evidence-and-derived-state) states.
- The core reaches the subpackage only through its loading functions (`ontology.load`,
  `pipeline.load`) and the stamp's YAML form; every other core function takes already-parsed values.
- **The core is the graph, its checks and its states;** `pipeline` is the first domain built on it.
  A domain that needs its own release cadence can leave for its own package, with its adapters,
  without a change to the core, because it imports only the core.
- Every public callable reads `f(subject, *rest)`: the graph, pipeline or node it acts on first, then
  what to do.
- **Names.** Each operation has one name and one owner: `query.diff` computes a diff and `report.diff`
  renders one. The step query is `next_steps` everywhere. alatyr writes no file: `report.dump` returns
  bytes, and the host writes them.

## Data model

All value types are `@dataclass(frozen=True)`. Those of the graph hold only immutable values; the
result a write operation returns and a `Field`'s default are the caller's own objects. A graph is built once and never mutated; a changed declaration means a new build.

```python
class Origin(enum.IntEnum):          # strongest last, so `origin >= trust` filters
    PROPOSED = 0     # a model proposed it; not acknowledged
    COMPUTED = 1     # a statistic or a derivation; claims no meaning
    INFERRED = 2     # read from prose; the support carries a quote
    SOURCE = 3       # read from a structured field of the material
    AUTHOR = 4       # declared by a person, or acknowledged by one

Pairs = tuple[tuple[str, str], ...]  # sorted by key, keys unique: the canonical immutable mapping
def pairs(mapping: Mapping[str, str]) -> Pairs: ...   # sorts, and refuses a non-string key or value

@dataclass(frozen=True)
class Node:
    id: str                      # from the material or a registry, never from model output
    kind: str
    label: str = ""
    attrs: Pairs = ()
    scope: str = ""              # "" is public; a view serves the scopes it names
    valid_from: str = ""         # ISO 8601 UTC; "" is unbounded
    valid_to: str = ""           # ISO 8601 UTC, exclusive; "" is unbounded

@dataclass(frozen=True)
class Support:
    where: str                   # a location: path, path#anchor, path::symbol
    origin: Origin               # how this source supports the edge
    quote: str = ""              # required when the support is INFERRED
    span: str = ""               # where in the location, e.g. "L12-L18"; opaque to alatyr
    version: str = ""            # which version of the material was read; opaque to alatyr
    digest: str = ""             # digest of the supporting material when it was read

@dataclass(frozen=True)
class Edge:
    relation: str
    source: str
    target: str
    supports: tuple[Support, ...]  # at least one
    condition: Condition = ()      # e.g. (Clause("goal", "in", ("exam", "review")),)
    valid_from: str = ""           # ISO 8601 UTC; "" is unbounded
    valid_to: str = ""             # ISO 8601 UTC, exclusive; "" is unbounded
    attrs: Pairs = ()              # outside the key
    scope: str = ""

    @property
    def origin(self) -> Origin: ...   # the strongest origin among the supports

@dataclass(frozen=True)
class Clause:
    key: str
    op: str                      # "in" | "not"
    values: tuple[str, ...]      # sorted, unique, non-empty

Condition = tuple[Clause, ...]   # sorted by key, one clause per key: a conjunction

@dataclass(frozen=True)
class EdgeKey:
    relation: str
    source: str
    target: str
    condition: Condition
    valid_from: str
    valid_to: str

Declaration = Node | Edge        # what a consumer's extractor emits

class Severity(enum.Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

@dataclass(frozen=True)
class Finding:
    code: str                    # e.g. "dangling", "orphan", "cycle", "node-conflict"
    severity: Severity
    subject: str | EdgeKey       # a node id or an edge's key
    message: str
    where: tuple[str, ...] = ()  # the locations a person inspects
```

- **An edge's key is `(relation, source, target, condition, valid_from, valid_to)`**, with the
  condition in its canonical `Condition` form (D-ALATYR-EDGE-TEXT). In code it is an `EdgeKey`. In
  JSON — the dump, a diff, the corpus or a finding's `subject` — it is an array, not a string that
  holds one (D-ALATYR-KEY-WIRE): `[relation, source, target, condition, valid_from, valid_to]`, an
  absent date as `null` and each clause as `[key, op, [values]]`, for example
  `["requires","unit/2","unit/1",[["goal","in",["exam"]]],null,null]`. A report
  may display it as `relation:source->target[key in a|b,key not c]@from..to`; that text is never
  parsed. Declarations of one key merge into one edge, and their supports join. One claim, many sources (D-ALATYR-SUPPORT-ORIGIN).
- **Validity** (D-ALATYR-VALIDITY, D-ALATYR-NODE-VALIDITY). The same claim over two periods is two
  edges. A node has one period, because its id is its key. Dates follow the
  grammar of § [Determinism](#determinism) and are compared after normalising.
  `valid_from` must be before `valid_to`, or the declaration is rejected.
- **`attrs` and `scope` of an edge** are outside its key (D-ALATYR-SUPPORT-DETAIL, D-ALATYR-SCOPE).
  Declarations of one key must agree on both, otherwise every declaration of that key is rejected
  with `edge-conflict`.
- **Origin belongs to the support.** An edge's origin is the strongest of its supports'. A card shows
  one support per neighbour, the first in canonical order (D-ALATYR-CANONICAL-BYTES), with that
  support's own origin, so a quote read from prose (`INFERRED`) never reads as the basis
  of an edge a person declared.
- **A node id is unique.** Declarations of one id with the same kind, label, attrs, scope and validity collapse into
  one node. Any difference rejects every declaration of that id with `node-conflict`, and the id then
  resolves as unknown. The result does not depend on the order of declarations.
- **A gap node** (D-ALATYR-GAP). A reference that resolves to no node becomes a node of the reserved
  kind `gap` with id `gap/<reference>`, at either end of an edge, instead of being dropped. The edge is kept and is
  **unresolved**: `dangling` lists it, and it satisfies nothing. It counts for no orphan rule, no
  coverage, no order, no cycle and no blocking answer. The `gap/` prefix is reserved, so a declared
  node with such an id is rejected.
- **No model output in a key.** An id comes from the material, a registry, or a manifest. A model may
  propose an edge (`PROPOSED`); it never names a node, so a `PROPOSED` edge with an unknown end is
  rejected (`proposed-unknown-node`) rather than turned into a gap.
- **Trust is a query parameter, not a property of the graph.** Order, cycles and gates read edges at
  `origin >= SOURCE` by default. `trust` may be lowered to `COMPUTED` and no further. A `PROPOSED` edge
  joins no query answer: `proposals(graph)` lists it until a person acknowledges it, and the consumer
  then records it as `AUTHOR`.

### Validity and versions

Validity and version answer different questions, and alatyr keeps them apart (D-ALATYR-VERSIONS).

- **Validity** — *when does the fact hold in the world?* It is `valid_from`/`valid_to` on a node or an
  edge, and a view's `at` selects a moment.
- **Version** — *which revision was it read from?* It is not a field of a node or an edge:
  - a support's `version` records which revision of the material it was read from;
  - the graph has no version of its own. Each build is a version, and `query.diff(old, new)` compares
    two of them; the consumer decides which revisions to build;
  - versions of one entity, such as two editions of a specification, are separate nodes joined by a
    relation the consumer's ontology declares, for example `supersedes`.
- **The `versioning` domain** answers over those editions — history, the current edition, the graph
  as of a revision — over the core like `pipeline` (§ [The `versioning` domain](#the-versioning-domain)).

### The ontology

The ontology is data the consumer owns, validated at load (D-ALATYR-ONTOLOGY).

```yaml
kinds:
  step: {}
  requirement: {}
  scenario: {}
  test: {}
relations:
  after:
    from: [step]
    to: [step]
    acyclic: true
    origins: [author]
  has:
    pairs:
      - [requirement, scenario]
    origins: [author, source]
  covered_by:
    from: [scenario]
    to: [test]
    origins: [author, source]
orphans:
  - kind: test
    needs: {incoming: covered_by}
    severity: warning
```

- **Direction.** An edge reads `source relation target`: `checks after tests`, `spec approved_by
  decision`. *Forward* follows the arrow from source to target, and *backward* goes against it.
- **Which kinds a relation joins** is given in one of two forms. In the first, `from` and `to` are
  lists of kinds, either of which may be `any`, and every pair of the product is allowed. In the
  second, `pairs` lists the allowed `[from, to]` pairs one by one, for a relation such as `has`, where
  the product would also allow `requirement has requirement`.
- `origins` lists the origins a relation accepts. A support with another origin is a rejection.
- `change: forward | backward` (default `forward`) says which way a change travels along the relation.
  `covered_by` is `forward`: a change to a scenario reaches its tests. `approved_by` is `backward`: a
  change to a decision reaches the specifications it approves. *Impact* follows `change`, and
  *provenance* goes the other way.
- `acyclic: true` makes a cycle in that relation a finding. `order` over such a relation puts an
  edge's target before its source: `checks after tests` orders `tests` first, and `unit requires
  basics` orders `basics` first.
- `gates: true | false` (default `true`) says whether an unsatisfied target blocks its source. A soft
  dependency is a relation with `gates: false`, such as azvedi's `recommends`: it is ordered but never
  blocks.
- `orphans` lists, per kind, which relation a node must have, with an optional `trust`. A node without
  that relation is an orphan finding, and an unresolved edge does not count. A rule's `trust` can only
  raise the view's threshold, never lower it (D-ALATYR-GAP-VISIBILITY): `orphans` reads the served
  graph, and a rule that wants stronger support than the view says so. Orphan rules are data
  because "orphan" means something different per kind.
- An ontology fails to load, with `CompileError`, if it:
  - names an unknown kind (`unknown-kind`) or, in an orphan rule, an unknown relation
    (`unknown-relation`);
  - gives a relation neither `from`/`to` nor `pairs`, or both (`relation-ends`);
  - has a field fault (`unknown-field`, `missing-field`, `bad-type`);
  - declares the reserved kind `gap` (`reserved-kind`).

## Building a graph

**Strings are Unicode scalar values** (D-ALATYR-UNICODE-INPUT). Every string a public core call takes —
an id, a label, an alias, a text passed to `names_in` — holds no lone surrogate. Otherwise the call
raises `UnicodeInputError` with the path of the value, such as `declarations[3].label`. `yamlsub`
already refuses one in a file; this rule covers values a consumer builds in code, which Python
cannot encode and JS would replace with U+FFFD.

```python
def build(declarations: Iterable[Declaration], ontology: Ontology, *,
          registry: Registry | None = None) -> Build: ...

@dataclass(frozen=True)
class Build:
    graph: Graph                 # holds `ontology`
    rejections: tuple[Finding, ...]
```

Build runs in a fixed sequence, so its result does not depend on the order of the declarations:

1. **Nodes.** Each node declaration is checked alone (known kind, no reserved id), then node ids are
   resolved as in § [Data model](#data-model).
2. **Resolution first** (D-ALATYR-RESOLVE-FIRST). Both ends of every edge declaration are resolved
   before any check: a node id stays as it is, and any other end is looked up by exact alias in the
   registry, if one is given (§ [Registry](#registry)). An end that resolves to nothing stays
   unknown.
3. **Edges, each alone.** Each edge declaration is then checked against the ontology, on its resolved
   ends, before any merge. It is rejected if:
   - its relation is unknown;
   - a date is outside the grammar of § [Determinism](#determinism) (`bad-date`), which holds for a
     node declaration too;
   - a support has an origin the relation does not accept;
   - an `INFERRED` support has no quote;
   - it has no support;
   - its known ends, resolved, join kinds the relation does not allow;
   - it is a `PROPOSED` edge with an unknown end;
   - neither of its ends is known (`no-known-end`).
4. **Merge.** Accepted edges of one key merge. An unknown end is keyed by the entity's id when
   an alias matched and by the reference otherwise, which is also what names its gap. Their supports
   are sorted by every field — strongest origin first, then `where`, `span`, `version`, `quote` and
   `digest` — and identical supports collapse into one (D-ALATYR-CANONICAL-BYTES). Supports that
   differ in any field are both kept. Declarations of one key that disagree on `attrs` or `scope` are
   rejected here (`edge-conflict`).
5. **Gaps** (D-ALATYR-GAP-ENDS). In each edge that is left, an end still unknown, source or target,
   becomes a gap node, and the edge is unresolved. A rejected declaration therefore creates no gap,
   and every gap has an edge.

- Build **rejects with a reason**, never silently: each rejection is a `Finding` naming the
  declaration and the rule, and for each end both the reference as written and the id it resolved
  to. A rejected declaration is not in the graph.

### Registry

An optional list of the entities a consumer knows and the names they go by (D-ALATYR-REGISTRY). It is
how a reference written by a person or a model reaches a node id without a model ever naming a node.

```python
@dataclass(frozen=True)
class Entity:
    id: str
    kind: str
    aliases: tuple[str, ...]     # exact names, the id itself included implicitly

@dataclass(frozen=True)
class Registry:
    entities: tuple[Entity, ...]

@dataclass(frozen=True)
class Mention:
    entity: str
    start: int                   # half-open [start, end), code points of the source text
    end: int

def names_in(text: str, registry: Registry) -> tuple[Mention, ...]: ...
```

- **Exact match only.** An alias matches after NFC normalisation over the segments below, in `build`
  as in `names_in` (D-ALATYR-UNICODE-INPUT), and nothing else: no case folding, stemming or fuzzy
  matching. A consumer that wants those writes them as aliases.
- **An ambiguous alias** — one alias of two entities, compared after NFC and with each entity's id
  counted among its aliases — makes `build` and `names_in` raise `CompileError` with the finding
  `alias-ambiguous` (D-ALATYR-ALIAS-CHECK). It is a fault of the registry, so no edge is rejected
  for it.
- **An entity with no declared node.** An alias resolves to the entity's id. If no node of that id is
  declared, the end is unknown and becomes the gap `gap/<entity id>`, so every alias of one entity
  leads to one gap. A reference that matches no alias becomes `gap/<reference>`.
- **`names_in`** finds every exact alias mention in plain text (D-ALATYR-NAMES-IN). It knows no
  document format: the consumer's extractor decides which text to pass and what a mention means.
  - **Segments.** The text is split into segments, each a base character with the combining marks
    after it, and each segment is normalised to NFC on its own. A boundary is a position before a
    character of combining class 0 where NFC of the segment before it, followed by that character,
    equals that segment's NFC followed by it (D-ALATYR-UNICODE-INPUT). A mark, category `M*`, starts
    no segment even with combining class 0, so `क` does not match inside `कि`. So conjoining Hangul jamo, as
    NFD text holds them, stay one segment and match the precomposed alias `가`. A match may start and end only on a
    segment boundary, so `e` followed by a combining acute matches the alias `é` and spans two code
    points of the source.
  - **Offsets** are half-open `[start, end)` in code points of the **source** text, mapped back
    through the segments, so a consumer cuts the mention out of what it passed.
  - **Word boundaries.** A letter is a character of Unicode category `L*`, a digit one of `N*`, and a
    mark `M*` belongs to the character before it. A match must not be preceded or followed by a
    letter or a digit.
  - **Overlaps.** The scan runs left to right. At each position it takes the longest alias that
    matches there and resumes after that match's end; mentions come back in text order and never
    overlap. One alias cannot name two entities, so a tie cannot occur.
  - **The Unicode version** (D-ALATYR-UNICODE-VERSION). Each interpreter brings its own tables: Python
    3.11 has Unicode 14.0, and a newer Python or Node has a later one. Characters assigned in 14.0
    normalise and classify alike in all of them, and the twins promise equal answers for those only.
    For a character assigned later, `names_in` and a digest may differ between interpreters. The
    corpus uses characters of 14.0 only.

### Not a source of truth

- The graph is **not committed** by a consumer as a source of truth. It is rebuilt in memory from the
  declarations; the stable dump (§ [Rendering and reports](#rendering-and-reports)) is a review
  surface and may be cached.

## Queries

Every query takes the graph first and returns typed results. The graph holds its ontology, so no
query takes one separately (D-ALATYR-CANONICAL). Every call that reads a graph — each query,
`proposals` and `diff` included, the reports and `node_state` — reads it through a view
(D-ALATYR-VIEW-ALL).

### Views

```python
@dataclass(frozen=True)
class View:
    trust: Origin = Origin.SOURCE        # the weakest edge origin served; below COMPUTED is refused
    when: Pairs | All = ()               # which conditional edges apply
    at: str = ""                         # ISO 8601 UTC; "" serves edges regardless of validity
    scopes: tuple[str, ...] = ()         # the scopes served besides the public one

def served(graph: Graph, view: View) -> Graph: ...   # the graph as the view sees it
```

- **Filter first, then traverse** (D-ALATYR-VIEW).
  - A node is served when its scope is public or named, and it is valid at `at`, if `at` is given.
  - An edge is served when all of these hold:
    - it and both its ends are served; for an unresolved edge, it and its known end are
      (D-ALATYR-GAP-VISIBILITY);
    - its origin is at least `trust`;
    - it applies under `when`;
    - it is valid at `at`, if `at` is given.
  - A query runs on `served(graph, view)` only, so no path, card, reach or order passes through what
    the view hides, and no answer reveals it. The one exception is the branch count of `order`, which
    looks past `when` (§ [Conditions](#conditions)), never past scope, trust or validity.
- **One value instead of several parameters.** Adding a filter later changes `View`, not the signature
  of every query.
- **A gap node is served when a served edge has it at either end.** An unresolved edge is decided first, by
  itself and its known end, and the gap follows from it, so the two rules never wait on each other.
- **The default narrows** (D-ALATYR-VIEW-ALL). `View()` serves the public scope at `SOURCE`. A call
  whose view was left out therefore answers or exports less, never more; a full export names every
  scope it serves.
- **Every call has the same default** (D-ALATYR-VIEW-DEFAULT): `view: View = View()`. `cycles` alone
  defaults to `View(when=ALL)`, because it checks every branch.
- **A hidden subject does not exist.** A call about one node — `reach`, `path`, `neighbourhood`,
  `blocking`, `card`, `node_state`, `history`, `current` — raises `CallRefused` `unknown-node` alike
  for a node the view hides and for one the graph lacks, so the refusal reveals nothing.
- `proposals` applies every filter of the view except `trust`, since every proposal is below it.
  `diff` applies the view to both graphs, so a node hidden in both appears nowhere in it, and one that
  moved from a public scope to a hidden one reads as removed.

| Query | Answer |
|---|---|
| `order(graph, relation, *, view=View())` | `tuple[str, ...]`: a topological order, target before source; raises `CycleError` naming the canonical cycle, or `BranchLimitError` (§ [Conditions](#conditions)) |
| `cycles(graph, *, view=View(when=ALL))` | `Cycles`: for each `acyclic` relation and each branch, every strongly connected component that holds a cycle, as its sorted nodes and one canonical cycle |
| `dangling(graph, *, view=View())` | `tuple[Dangling, ...]`: gap nodes with the unresolved edges that join them and their supports |
| `orphans(graph, *, view=View())` | `tuple[Finding, ...]`: nodes that break an orphan rule, as `orphan` |
| `reach(graph, node, *, relations, direction, depth, view=View())` | `tuple[Reached, ...]`: the nodes reachable, with the path to each; `direction` is `forward`, `backward`, `impact` or `provenance` |
| `path(graph, source, target, *, relations, view=View())` | `tuple[Step, ...] \| None`: the shortest path, or none |
| `neighbourhood(graph, node, *, relations, depth, view=View())` | `Neighbourhood`: neighbours grouped by relation and direction, with supports — the data of a node card |
| `blocking(graph, node, *, satisfied, view=View())` | `tuple[Step, ...] \| None`: for a node that cannot be reached, the path of unsatisfied predecessors that blocks it, over relations with `gates: true` |
| `proposals(graph, *, view=View())` | `tuple[Edge, ...]`: every `PROPOSED` edge the view serves but for its origin, with its supports |
| `diff(old, new, *, view=View())` | a `Diff`: nodes and edges added, removed and changed between two builds |

```python
@dataclass(frozen=True)
class Step:                              # one edge walked
    relation: str
    direction: str                       # "forward" | "backward"
    node: str                            # the node it leads to

@dataclass(frozen=True)
class Cycle:
    relation: str
    branch: tuple[tuple[str, str | None], ...]   # key -> value; None is "none of them"
    component: tuple[str, ...]           # sorted
    nodes: tuple[str, ...]               # the canonical cycle, its first node not repeated

@dataclass(frozen=True)
class Cycles:
    cycles: tuple[Cycle, ...]            # by relation, component, branch
    findings: tuple[Finding, ...]        # one `cycle` per relation and component, and `too-many-branches`

@dataclass(frozen=True)
class Dangling:
    gap: str
    edges: tuple[Edge, ...]              # by key

@dataclass(frozen=True)
class Reached:
    node: str
    path: tuple[Step, ...]

@dataclass(frozen=True)
class Neighbour:
    node: Node
    depth: int                           # from 1
    via: str                             # the node it was reached from
    relation: str
    direction: str                       # "forward" | "backward", from `via`
    edges: tuple[Edge, ...]              # by key: conditions and periods may give several

@dataclass(frozen=True)
class Neighbourhood:
    node: Node
    neighbours: tuple[Neighbour, ...]    # by depth, via, relation, direction, node id

@dataclass(frozen=True)
class NodeChange:
    before: Node
    after: Node

@dataclass(frozen=True)
class EdgeChange:
    before: Edge
    after: Edge

@dataclass(frozen=True)
class Diff:
    nodes_added: tuple[Node, ...]        # nodes by id, edges by key
    nodes_removed: tuple[Node, ...]
    nodes_changed: tuple[NodeChange, ...]
    edges_added: tuple[Edge, ...]
    edges_removed: tuple[Edge, ...]
    edges_changed: tuple[EdgeChange, ...]
```

- **What `order` lists** (D-ALATYR-ORDER-NODES): every served node whose kind the relation joins, at
  either end. A study unit that requires nothing and that nothing requires is still in the plan. With
  `any` in the relation that is every node. A gap is never listed.
- `reach` answers by node id and leaves out the node it started from. `path` from a node to itself is
  the empty tuple, and no path is `None`. `blocking` is `None` when nothing blocks the node; otherwise
  its last step leads to the unsatisfied node with no unsatisfied predecessor of its own.
- An edge moved to another target has another key, so `diff` holds it as one removed and one added;
  `report.diff` shows the pair as re-pointed.
- **Impact** is `reach(..., direction="impact")`: each relation is followed the way its `change`
  says. **Provenance** follows each relation the other way. In the traceability example
  (§ [A.2](#a2-traceability)): the provenance of a specification over
  `approved_by` gives the decisions that approve it. The impact of a decision over `approved_by` gives
  the specifications it approves. The impact of a specification over `has` and `covered_by` gives the
  tests to re-run.
- A query never fails on a gap node; it reports it.

### Conditions

A condition is a conjunction of clauses, one per key, and each clause is a set of values
(D-ALATYR-CONDITIONS). In YAML:

```yaml
condition:
  goal: [exam, review]       # goal is exam or review
  track: basic               # a single value is a set of one
  role:
    not: [guest]             # role is anything but guest, unset included
```

- **Matching.** An edge with an empty condition always applies. Otherwise every clause must hold
  under `when`:
  - `in` holds when `when` has the key and its value is in the set;
  - `not` holds when the key is unset or its value is outside the set.
- **`when`.** The default `when=()` sets no key, so it applies unconditional edges and edges whose
  clauses are all `not`. `when=ALL` applies every edge, for views such as a card or a dump. `order`,
  `path` and `blocking` refuse `ALL` over a relation with conditional edges, because one answer would
  mix branches that exclude each other.
- **Branches** (D-ALATYR-BRANCHES). `cycles` checks every branch by default. For one key, the values
  that matter are:
  - every value the clauses of the component's edges name;
  - *none of them* — the key unset, or set to a value no clause names. Both fail every `in` and pass
    every `not`, so they are one branch value, not two.

  A branch gives each key one of these, so negation adds no value at all. The branches of a component
  are the product over its keys: keys in code-point order, each key's values in code-point order with
  *none* last, enumerated lexicographically. Their number is that product.
- **Only cyclic components are enumerated.** `cycles` first takes the strongly connected components
  of the relation with every edge applied. If the union of all branches is acyclic, no branch has a
  cycle and the check ends. Otherwise branches are enumerated only inside each cyclic component, and
  only over the keys its edges use. More than 256 branches in one component is a `too-many-branches`
  finding of severity error. The component is then **unproven**: a gate on an `acyclic` relation
  fails on it as on a cycle, and `order` over that relation raises `BranchLimitError` with the
  relation and the component's sorted nodes, so a consumer that only looks for `cycle` findings
  cannot accept an unchecked graph.
- **`order` counts branches before `when`** (D-ALATYR-BRANCH-LIMIT). It takes the component's edges as
  the view serves them with every condition applied, so its limit is the one `cycles` reports. It
  refuses even when the branch `when` selects is acyclic by itself.
- **Representation.** A clause is matched as a set-membership test, and branches are independent of
  each other. An implementation may therefore hold each key's values as a bit set and check branches
  in parallel; the answer is the same either way.
- A cycle is reported with its branch, so a cycle that exists only in another branch blocks nothing.

### Determinism

The JavaScript twin must give the same answers byte for byte, so no answer depends on hash order,
insertion order or a library's choice.

- Strings compare by Unicode code point. JavaScript compares UTF-16 code units, so the twin compares
  code points explicitly.
- `order` is Kahn's algorithm that always takes the smallest ready id. It does not use
  `graphlib.TopologicalSorter`, whose order depends on insertion.
- Among shortest paths, `path` and `reach` choose the lexicographically smallest, comparing step by
  step the pair (relation, node id). A breadth-first search that expands neighbours in that order
  yields it.
- A cycle is reported as its strongly connected component (sorted node ids) plus one canonical cycle.
  That cycle starts at the smallest id of the component and is the lexicographically smallest of the
  shortest cycles through it. Elementary cycles are not enumerated: their number grows exponentially.
- Severity sorts by rank: error, warning, info. Findings sort by severity, code,
  subject, location and message, a subject by its canonical JSON
  text, so node ids come before edge keys; supports sort as in
  § [Building a graph](#building-a-graph), and a card shows a neighbour's first support in that
  order (D-ALATYR-CANONICAL-BYTES).
- **Several faults at once.** `Moved` names the first kind that differs, in code-point order.
  `Verdict.missing` goes in pipeline order and then in the order of `closes_by`. `NodeState.reasons`
  goes in the order of the state table. `RegionError` reports the first fault of a scan from the top
  (§ [Digest](#digest)). `CompileError` carries every finding, sorted.
- **Canonical JSON**, for the dump, `report.json` and the corpus:
  - UTF-8 without a BOM; object keys sorted by code point; no whitespace between tokens;
  - in strings only `"`, `\` and U+0000–U+001F are escaped, the first two as `\"` and `\\`, the
    controls as `\u00xx` in lowercase hex; every other character is written as itself;
  - numbers are integers only, written in the shortest decimal form, never `-0`;
  - a dump is one record per line, and every line, the last included, ends with `\n`.
- **Dates have one grammar** (D-ALATYR-KEY-WIRE): `YYYY-MM-DD`, or `YYYY-MM-DDThh:mm:ss` followed by
  `Z` or an offset `±hh:mm`.
  - The date exists in the Gregorian calendar, hours run from 00 to 23, minutes and seconds from 00
    to 59, in the offset too. So `24:00:00`, a second `60` and a fraction are refused.
  - The value is rewritten to `YYYY-MM-DDThh:mm:ssZ` before any key is built or compared: a bare date
    is midnight UTC, an offset converts to UTC, and `2026-01-01` and `2026-01-01T00:00:00Z` are one
    value. A year outside 0001 to 9999, before or after the conversion, is refused.
  - `build` normalises the dates of a declaration and rejects a bad one (`bad-date`). A call that
    takes a view normalises its `at` and raises `DateError` with the path and the value.

### JSON forms

Canonical JSON fixes the bytes; this rule fixes the objects (D-ALATYR-JSON-FORMS). It holds for the
dump, `report.json`, the corpus, and the forms a digest is taken over.

| Value | JSON form |
|---|---|
| a value type | an object with **every** field under its name, defaults included |
| an enum | its string value; an `Origin` is its name in lowercase, such as `"source"` |
| `Pairs`, a mapping from ids | an object |
| a tuple or a list | an array, in the order its section defines |
| `None`, an absent date | `null`; any other empty string stays `""` |
| `EdgeKey`, `Clause` | arrays (§ [Data model](#data-model)) |
| `ALL` | `"all"` |
| a `yamlsub` mapping | an array of `[key, value]` pairs, because its order counts |
| a node | `{"node": id, "kind", "label", "attrs", "scope", "valid_from", "valid_to"}` |
| an edge | `{"edge": key, "attrs", "scope", "supports"}`; its origin follows from the supports |
| bytes | a string when they are UTF-8 text, as a dump is; else `{"$base64": …}` |

A dump holds one node or edge per line: first the nodes by id, gaps included, then the edges by the
canonical text of their key.

## Evidence and derived state

A node's state is derived, never typed. alatyr reads evidence through providers the caller passes in
and binds it to what it was about.

```python
class EvidenceKind(enum.Enum):
    OBSERVED = "observed"
    INDEPENDENT = "independent"

@dataclass(frozen=True)
class Binding:
    kind: str        # opaque, named by the consumer, e.g. "digest", "revision", "snapshot"
    value: str

@dataclass(frozen=True)
class Evidence:
    name: str                    # the evidence a step or node declares, e.g. "tests"
    kind: EvidenceKind
    binding: Binding
    outcome: str                 # "pass" | "fail" | a consumer's own value
    by: str                      # who produced it: the run itself, CI, another stage's account
    seq: int                     # the provider's recording order for this name; 0 .. 2**53 - 1
    scope: Pairs = ()            # where it was produced, e.g. (("run", "r7"), ("session", "s2"))
    where: str = ""              # a location for a person to inspect

@dataclass(frozen=True)
class Requirement:
    name: str
    kind: EvidenceKind
    binds: str                   # a binding kind
    outcome: str = "pass"
    issuers: tuple[str, ...] = ()    # when set, only records whose `by` is listed count

@dataclass(frozen=True)
class Context:
    bindings: Pairs              # the snapshot: binding kind -> its current value
    scope: Pairs                 # the current scope, e.g. run and session; keys are the caller's

@dataclass(frozen=True)
class Policy:
    scoped: tuple[tuple[EvidenceKind, tuple[str, ...]], ...]
        # per kind, the scope keys a record must share with the context; a kind not listed shares none

class Provider(Protocol):
    def read(self, name: str, context: Context) -> tuple[Evidence, ...]: ...

def judge(requirement: Requirement, records: Iterable[Evidence], context: Context,
          policy: Policy) -> Judgement: ...

@dataclass(frozen=True)
class Judgement:
    met: bool
    reason: str | None           # None when met, else a reason of the filter table below
    record: Evidence | None      # the record the outcome filter read; None when none reached it
```

**The core holds no policy** (D-ALATYR-EVIDENCE-POLICY). It knows the two kinds of evidence as values
and matches records by the policy it is given; what a run or a session is, and which kind crosses a
stage boundary, is a domain's. `judge` and every call built on it take the policy as an argument with
no default, so a consumer that judges a plain node passes the policy that fits it, for example one
that scopes nothing.

- **Providers are keyed by evidence name**: `providers: Mapping[str, Provider]`, one provider per name.
  If a requirement names evidence with no provider, the call raises `ProviderMissing`.
- **No evidence is a valid answer**, an empty tuple. A provider that cannot read its source raises;
  alatyr does not turn a failure into "missing".
- **A provider returns every record of the name** (D-ALATYR-PROVIDER-ALL), of any binding value, run,
  session or stage, and alatyr filters. A provider that returned only records at the current value
  would hide earlier failures, and a loop would never run out. The cost is that a long log is read
  whole. The context is passed so that a provider can find its log, not so that it can filter.
- **Two kinds of evidence**, whose meaning the policy gives:
  - `OBSERVED` — what the caller itself saw, such as the tests a hook watched and their exit code;
  - `INDEPENDENT` — a check made by another party, such as a separate service or another stage's
    account.

  Either is valid only while its binding equals the context's current value: a change after the
  check moves the value and voids it.
- **A requirement is met** (D-ALATYR-EVIDENCE-ORDER) when the following hold:
  - Its name has records of its kind, bound to its binding kind at the context's current value of
    that kind, by one of its `issuers` when it names any, and sharing with the context every scope key
    the policy lists for that kind.
  - Among those records, the latest one by `seq` has the required outcome. A `fail` recorded after a
    `pass` therefore leaves the requirement unmet.
- **`seq` is total** (D-ALATYR-SEQ). It is an integer from 0 to 2⁵³ − 1, unique per evidence name.
  Two records of one name with one `seq` that differ in any field raise `EvidenceConflict`, a defect
  of the provider; identical records collapse into one. Reading a fixture refuses a `seq` outside the
  range, so a value above 2⁵³ that a JS `Number` rounded is refused there too.
- **Integers in JSON are read lexically** (D-ALATYR-CORPUS-TYPES). A reader checks the number's text
  against `0|-?[1-9][0-9]*` within ±(2⁵³ − 1) before converting it, and refuses a fraction, an
  exponent and `-0`, which JS tells apart from `0`. Python reads `1.0000000000000001` as a float and JS as `1`; the lexical check refuses it
  in both, so the twins never diverge on a value one of them rounded.

  A step's `closes_by` is a conjunction: every requirement must be met.
- When a requirement is unmet, the answer gives one reason (D-ALATYR-MISSING-REASON). A step in the span
  of a loop first gets `exhausted` or `reopened`, in that order (§ [Bounded loops](#bounded-loops)).
  Otherwise the records pass these filters in turn, and the reason is the first that leaves none:

  | Filter | Keeps | Reason |
  |---|---|---|
  | name | records of the requirement's name | `absent` |
  | kind | of its kind | `wrong-kind` |
  | binding | of its binding kind at the current value | `stale-binding` |
  | issuer | by a listed issuer, if it lists any | `wrong-issuer` |
  | scope | that share the policy's scope keys with the context | `wrong-scope` |
  | outcome | the latest of them, if it has the required outcome | `outcome` |

  For example, for a `repeats` name a pass by the listed `ci` in another run and a pass by someone
  else in this run give
  `wrong-scope`: the issuer filter keeps the first, and the scope filter drops it. A context with no
  value of the binding kind is a fault of the call, `CallRefused` `binding-missing`.
- **One decision, one snapshot** (D-ALATYR-SNAPSHOT). The context's bindings are fixed for the whole
  call. alatyr reads each provider at most once per evidence name per call, with that context, and
  every verdict returns the bindings it was decided on. The host's adapter performs a write only on
  those bindings: it confirms the current value just before the write and asks again if it moved
  (an example is in § [Appendix](#a1-a-pre-commit-pipeline)).

### Digest

`digest(parts, *, allowed)` is sha256 over canonical bytes the caller passes. alatyr reads no file;
the caller hands it bytes (D-ALATYR-DIGEST).

```python
@dataclass(frozen=True)
class Part:
    path: str        # relative POSIX path, NFC, no "", "." or ".." segment, no leading "/"
    data: bytes
    text: bool = True
    regions: bool = False    # apply the fence and marker rules; for a document with regions

def digest(parts: Iterable[Part], *, allowed: Collection[str] = ()) -> str: ...   # "d1:<hex>"
```

- **Parts** sort by path in code-point order. A repeated path or a path outside the form above raises
  `CallRefused` `bad-path`.
- **A text part** is decoded as strict UTF-8, normalised to NFC, and has CRLF and CR turned into LF. One
  that is not UTF-8 raises `CallRefused` `bad-text`. The result is encoded back to UTF-8. A binary
  part is taken as is.
- **Regions** (D-ALATYR-DIGEST-REGIONS). In a text part with `regions` set, each generated region whose
  id is in `allowed` is replaced by its begin-marker line alone, its `\n` included, so regenerating a
  region changes nothing but moving it does. Without the flag a marker line is ordinary text, so a
  test file that quotes a marker has a digest like any other. A host that forgets the flag on a
  document sees its digest move with each regeneration.
- **Each part is framed** as the following bytes, and the frames are concatenated in path order:
  1. `T` for a text part or `B` for a binary one;
  2. the path's byte length in decimal ASCII, then `:`, then the path's UTF-8 bytes;
  3. the body's byte length in decimal ASCII, then `:`, then the body.
- **The digest** is `d1:` followed by the lowercase hex of sha256 over the concatenation. The
  generation prefix makes a change in canonicalisation visible.
- **Code fences** are recognised at column 1 only (D-ALATYR-FENCES, D-ALATYR-FENCE-COLUMN). A fence
  opens on a line that starts with 3 or more `` ` `` or `~`; a backtick fence's info string holds no
  backtick. It closes on a line of the same character, at least as long, indented by at most 3 spaces
  (D-ALATYR-FENCE-CLOSE), with nothing after but spaces or tabs. Containers — list items and block
  quotes — are not parsed: a fence or a marker inside one is indented or prefixed, so it is text. A
  column-1 fence or marker line also ends an open list item or paragraph in CommonMark, so outside
  the cases below the scanner agrees with CommonMark on every line it recognises. A document shows a
  fence inside an example with a longer outer fence.
  An unclosed fence runs to the end of the document: its markers are ignored and its text stays in
  the digest.
- **Not supported.** A document does not use these forms, because the scanner reads them otherwise
  than CommonMark:
  - a top-level fence whose opening line is indented 1 to 3 spaces. The opener is text, so its
    column-1 closing line reads as an opener and hides the regions below it, and a column-1 marker
    inside it counts as a marker. A required region hidden this way is reported as `region-missing`;
  - a column-1 fence or marker line inside an HTML block, such as a comment of several lines;
  - a document whose lines end in a lone `\r`.
- **Line ends** (D-ALATYR-LINE-ENDS). `regions` and `replace` take a line to end in `\n` or `\r\n`, and
  no other character ends one. A region's body is returned with `\n`, so it compares with a render.
  `replace` writes the body with the line end of the region's begin marker and leaves the rest of the
  document untouched.
- **Markers** are those of § [Rendering and reports](#rendering-and-reports). A marker counts only
  outside a fence, as a whole line starting at column 1, no tab and nothing else: exactly
  `<!-- alatyr:begin <id> -->` or `<!-- alatyr:end <id> -->`. A line that only resembles a marker is
  plain text. A region id matches `[A-Za-z0-9][A-Za-z0-9._/-]*` and has at most 128 characters.
  Each of the following raises `RegionError` with its code, line and id (D-ALATYR-BODY-END):
  - an unpaired marker, `region-unpaired`;
  - a nested marker, `region-nested`;
  - a region id repeated within a document, `region-repeated`;
  - a region id not in `allowed`, `region-not-allowed`;
  - in `regions`, an id of `required` the document lacks, and in `replace`, a `region_id` the
    document lacks, `region-missing`, with `line` null and the first missing id in code-point order;
  - in `replace`, a body with an unclosed fence or a marker line, `region-body`, with the line
    within the body (D-ALATYR-BODY-FENCE), and a non-empty body that does not end in `\n`,
    `region-body` at the body's last line; an empty body is allowed. The body is inserted as
    given but for its line ends, or not at all.

  The document is scanned from the top, and the first fault met is raised. On one line the order is
  `region-not-allowed`, `region-nested`, `region-repeated`, `region-unpaired`. A region still open at
  the end is `region-unpaired` at its begin marker, then comes `region-missing`, then the body's own
  faults.

  An arbitrary marker therefore cannot hide hand-written text from the digest.
- The conformance corpus holds reference digests, so the twin produces the same bytes.

### Stamps and derived states

A stamp records that a node was reviewed at a digest, together with what it rested on at that moment
(D-ALATYR-STAMP). Stamps are inputs the consumer stores; only the consumer's tool writes one, and only
after an independent review. Nobody writes a state.

```python
@dataclass(frozen=True)
class BasisEntry:
    relation: str
    direction: str       # "forward" | "backward", from the stamped node
    node: str
    digest: str

@dataclass(frozen=True)
class Stamp:
    node: str
    digest: str                          # the node's digest when reviewed
    over: tuple[tuple[str, str], ...]    # the (relation, direction) pairs the basis was taken over
    trust: Origin                        # trust, when and scopes: the view the review was made under
    when: Pairs | All
    scopes: tuple[str, ...]              # sorted
    basis: tuple[BasisEntry, ...]        # sorted by (relation, direction, node), each once
    material: Pairs                      # location -> digest of the material the review relied on
    by: str
    report: str
    seq: int                             # the consumer's recording order; for one node the largest counts;
                                         # 0 .. 2**53 - 1, unique per node (D-ALATYR-SEQ)

class NodeStateKind(enum.Enum):
    DRAFT = "draft"
    CHANGED_AFTER_REVIEW = "changed-after-review"
    BASIS_CHANGED = "basis-changed"
    EVIDENCE_CHANGED = "evidence-changed"
    VERIFIED = "verified"

@dataclass(frozen=True)
class NodeState:
    node: str
    state: NodeStateKind                 # the first that holds, in the order of the table below
    reasons: tuple[str, ...]             # every condition that holds

def basis(graph: Graph, node: str, over: Iterable[tuple[str, str]], *, nodes: Mapping[str, str],
          view: View = View()) -> tuple[BasisEntry, ...]: ...
def node_state(graph: Graph, node: str, stamps: Iterable[Stamp], *, nodes: Mapping[str, str],
               materials: Mapping[str, str], view: View = View()) -> NodeState: ...
def stamp_value(stamp: Stamp) -> yamlsub.Value: ...                       # the YAML form
def load_stamp(parsed: yamlsub.Parsed, path: yamlsub.Path) -> Stamp: ...
```

`nodes` maps node ids to their current digests and `materials` maps material locations to theirs
(D-ALATYR-STAMP-DIGESTS): a node and a file of one name are never confused. The caller computes both
with `digest`. The latest stamp of the node is compared with the graph and the digests:

- **The basis** is every edge the view serves over the stamp's `over`, unresolved edges included. A gap
  enters it with an empty digest, so a citation that starts or stops dangling moves the state. The
  basis lists neighbours, not edges: a second edge to one neighbour over the same relation and
  direction, such as another period, adds no entry. A consumer builds a stamp's basis with `basis`.
  It lists the neighbours by the same internal function as `node_state`, so the two cannot differ;
  only their answer to a missing digest does.
- **The view is part of the stamp** (D-ALATYR-STAMP-VIEW). `node_state` raises `CallRefused`
  `view-mismatch` when its view differs from the stamp's `trust`, `when` or `scopes`: a private
  neighbour the reader cannot see would otherwise read as a changed basis. A reader with less access
  therefore learns no state. `at` is not recorded, since time is one of the changes a state shows.
- **A missing digest.** No digest for the stamped node itself is the caller's error, `DigestMissing`,
  and so is one for a neighbour in a call to `basis`. In `node_state` no digest for a basis neighbour
  is `basis-changed` with the reason `digest-missing`; no digest for a
  material location is `evidence-changed`, as the table says.

| State | When (the first that holds) |
|---|---|
| `draft` | no stamp |
| `changed-after-review` | the node's current digest differs from the stamp's |
| `basis-changed` | the current basis over the stamp's `over` differs from its `basis` as an `(relation, direction, node) → digest` map: a neighbour was added or removed, an edge now points elsewhere, or a neighbour's digest changed. One case is a decision that approves a specification changing after the specification was accepted |
| `evidence-changed` | a `material` location's current digest differs or is missing |
| `verified` | none of the above |

Comparing maps, not sets of digests, means replacing decision `D1` with a `D2` of the same content
still moves the node to `basis-changed`.

## The pipeline module

A pipeline is data; alatyr compiles it to a graph of `step` nodes joined by `after`, and answers over
it. A pipeline is one stage (D-ALATYR-STAGE).

Every name in a pipeline — step ids, roles, evidence names, binding kinds, outcomes and writes — is the
consumer's and opaque to alatyr (D-ALATYR-ENGINE). A minimal example:

```yaml
id: publish-flow
title: Publish flow
steps:
  - id: prepare
    role: author
    instructions: |
      Prepare the content.
    closes_by:
      - {name: prepared, kind: observed, binds: content, outcome: pass}
  - id: verify
    role: author
    after: [prepare]
    instructions: |
      Run the declared checks on the content.
    closes_by:
      - {name: verified, kind: observed, binds: content, outcome: pass}
  - id: review
    role: reviewer
    after: [verify]
    instructions: |
      Review the content in a fresh context. Each finding carries its grounds.
    closes_by:
      - {name: review-verdict, kind: independent, binds: content, outcome: pass}
    loop:
      back_to: prepare
      rounds: 2
      on_exhausted: owner
  - id: publish
    role: owner
    after: [review]
    instructions: |
      Publish the reviewed content.
    writes: [publish]
```

alatyr knows only that `content` is a binding kind whose current value the caller passes in the
context. What `content` means and how its value is computed — a digest, a revision, a snapshot id —
is the consumer's. The appendix shows a consumer's real pipeline
(§ [A.1](#a1-a-pre-commit-pipeline)).

**Bind before the write** (D-ALATYR-WRITE-BINDING). A requirement that gates a write binds to a value
that exists before the write: the state the write is about to make durable. Binding to a value that
only the write creates would either never open the step or check something older than what is
written. The consumer's write adapter performs the write on exactly the value the verdict names
(D-ALATYR-SNAPSHOT).

**A step** has the following fields:

- `id`, `role` and `instructions` (markdown);
- `after` — its predecessors;
- `closes_by` — the requirements that close it;
- `writes` (optional, action steps only) — the outward writes it allows;
- `loop` (optional) — see § [Bounded loops](#bounded-loops);
- `repeats` (optional) — see § [Stages and `repeats`](#stages-and-repeats).

A step with no `closes_by` is an *action step*, such as `publish`. It never closes, so it may not be a
predecessor of another step (D-ALATYR-ACTION-OPEN). A step is an action step by leaving the field out;
an explicit `closes_by: []` is a compile error.

**Only an action step writes** (D-ALATYR-WRITE-ALLOW). A step's `writes` are allowed when the step is
`OPEN`, that is, when every predecessor is `CLOSED`. A step with `closes_by` may not declare `writes`:
it would be `OPEN` before its own checks pass, so its write would run ahead of them. A check that
gates a write is therefore always a predecessor of the action step that performs it, as `review` is of
`publish` above.

### Step state

One evaluator (D-ALATYR-CLOSED) first computes each loop's state (§ [Bounded loops](#bounded-loops)),
then gives every step its state, walking the steps in pipeline order:

1. `CLOSED` — the step has at least one `closes_by` requirement, every predecessor is `CLOSED`, every
   `closes_by` requirement is met, the step is not reopened, and it is not in the span of an exhausted
   loop (D-ALATYR-EXHAUST-HOLD). An action step is never `CLOSED` (D-ALATYR-ACTION-OPEN).
2. `EXHAUSTED` — the step is in the span of an exhausted loop (D-ALATYR-LOOP-STOP,
   D-ALATYR-EXHAUST-HOLD).
3. `BLOCKED` — a predecessor is not `CLOSED`.
4. `OPEN` — otherwise.

`CLOSED` is reached only through closed predecessors. If the content changes after the review, the
`content` value moves, `prepare` loses its evidence, and every step after it is `BLOCKED`. `publish`
then stays refused, however fresh the review's own record looks. `check`, `may_write`, `next_steps`
and `tree` all read this one evaluator.

**Evaluation is iterative.** The evaluator walks the steps once in pipeline order (§ [Determinism](#determinism)),
and each state reads its predecessors' states, which are already computed. There is no recursion, so
no depth limit applies. Cycles are excluded twice:
- compilation refuses a cycle outside a loop, and the evaluator does not follow a loop's back edge;
- the evaluator still checks that its order covers every step, and raises `PipelineDefect` if it
  does not.

The walk costs O(steps + edges) per call. Reading evidence adds O(R) for the R records the providers
return, plus O(R log R) where records of one name are ordered by `seq`; with a long evidence log
the reading, not the walk, dominates.

### Bounded loops

A loop is a back edge from its step to `back_to`, outside the acyclic check (D-ALATYR-LOOP). Its
fields are `back_to`, `rounds` (an integer from 1 to 100), `on_exhausted`, and `on`, the name of the
loop step's requirement whose failure counts; `on` may be left out when the loop step has one
requirement and is required when it has several (D-ALATYR-LOOP-SPAN).

- **The span** is every step reachable from `back_to` from which the loop step is reachable, both
  included. A step that only sits between them in pipeline order, on a parallel branch, is not in it.
  The spans of two loops may not share a step; that is a compile error.

The loop's state is computed **before** the walk over the steps (D-ALATYR-LOOP-STOP), from the
records that match the `on` requirement and, inside a workflow, the context's `workflow` and `stage`
(D-ALATYR-LOOP-ATTEMPT). Attempts are counted in the context's run, and spent values are taken from
every run (D-ALATYR-RUN-UNIT; § [Stages and `repeats`](#stages-and-repeats) says what a run is). A record matches `on` when it has its name, its kind and its binding kind and,
when `on` names `issuers`, one of them as issuer:

- **A spent value** is a binding value of the `on` requirement's kind at which a matching record has an
  outcome other than `on`'s `outcome`, in any run. Neither the run nor the session filters it, so
  starting a new one does not turn a value that failed into one that passes.
- **An attempt** is a value at which such a record exists in the current run, however many records it
  holds there: a retried flaky check at the same value spends no second round. Attempts are ordered by
  the `seq` of the value's first such record in the run. Failures in other runs are no attempts of
  this one. Failures in other stages, and records by an issuer `on` does not list, neither count nor
  spend a value.
- **A spent value reopens the span.** While the context's current value of that kind is spent, no
  span step is `CLOSED`, whatever kind its own evidence binds and even with a `pass` recorded after
  the failure; the reason is `reopened`. So `next_steps` offers `back_to` again, once every
  predecessor of `back_to` is `CLOSED`. A new round needs a changed
  binding: a failing review means something has to change.
- **Exhaustion.** The loop exhausts at its `rounds`-th attempt, at the attempt `2 × rounds`, and so on:
  at each multiple of `rounds`. It *is* exhausted while any exhaustion it has reached is not
  resumed. Then no span step is `CLOSED` at any binding value (D-ALATYR-EXHAUST-HOLD): every span step
  is `EXHAUSTED` with the reason `exhausted`, ahead of `BLOCKED` and `OPEN`, so a pass recorded at a new
  value does not open the write the loop gates. Until a `resume`,
  `next_steps` returns one `Handoff` to `on_exhausted` for the loop and no `Ready` for its span. The
  failure that exhausts the loop therefore never offers `back_to` once more. Exhaustion voids no
  evidence.
- **Resume** (D-ALATYR-RESUME-BIND). Only the `on_exhausted` party resumes an exhausted loop. It
  records the evidence `loop:<step id>`, kind `INDEPENDENT`, outcome `resume`, in the run and, inside a
  workflow, with its `workflow` and `stage`, bound to the value of the attempt that exhausted the loop, which the `Handoff` names. When
  several exhaustions are not resumed, because failures came in before an answer, it names the
  earliest. That lifts
  this one exhaustion and grants `rounds` more attempts. Several records at the value count once, and
  a record at any other value grants nothing. Spent values stay spent.
  - *Example.* With `rounds: 2`, failures at `v1` and `v2` exhaust the loop at `v2`. A `resume` bound to
    `v2` allows two more failing values, `v3` and `v4`, and the loop exhausts again at `v4`.
  - alatyr cannot tell who wrote a record or whether it was written before the failure at that value.
    The host's provider for `loop:<step id>` returns only records the `on_exhausted` party made in
    answer to a `Handoff`.
- **A new run after exhaustion.** A new run starts with no attempts, so it is a way past the hand-off.
  Only the `on_exhausted` party starts one after an exhaustion, and the host enforces it: alatyr reads
  the run from the context and cannot tell who began it.

### Stages and `repeats`

**A run is one delivery** (D-ALATYR-RUN-UNIT). A pipeline used alone runs up to its write, and the next
delivery is a new run. In a workflow one run covers the whole chain of stages, a fix after a failed
stage included. The host names the run in the context's scope, and does not begin one for each call
or each attempt: a loop's rounds would then never run out.

**The pipeline's policy** (D-ALATYR-EVIDENCE-POLICY, D-ALATYR-OBSERVED-SCOPE). Every pipeline call
reads a `Context` whose scope holds the keys `run` and `session`, and refuses one without them. Its
policy is `OBSERVED → (run, session)`, `INDEPENDENT → ()`; when the scope also holds `workflow` and
`stage`, as it does inside a workflow, the policy is `OBSERVED → (run, session, workflow, stage)`
(D-ALATYR-STAGE-SCOPE, D-ALATYR-WORKFLOW-ID):

- `OBSERVED` evidence counts only within the run and the session that observed it. A new run, even in
  the same session and at the same binding, observes again, so yesterday's `pass` closes nothing.
- `INDEPENDENT` evidence counts across runs at the same binding value. A requirement that names
  `issuers`, such as `issuers: [ci]`, counts only records by them.

A pipeline is one stage. A hand-off to another stage is a hand-off to another pipeline, through a
workflow edge, and no `OBSERVED` record crosses it. Two stages may share a run, a session and a binding
value, so the `stage` key is what keeps a `pass` observed in one stage from closing a requirement in
the next. Two workflows may each have a stage named `review`, so the `workflow` key keeps those apart
too, in evidence, in loops and in attestations.

`repeats` lists names of evidence an earlier stage observed that this step establishes again: by
running the check itself when the requirement is `observed`, or by reading it from another party when
it is `independent`. The compiler requires each name in `repeats` to appear in the step's own
`closes_by`, and the render shows it. For such a name the policy also asks for the same `run`, and
inside a workflow the same `workflow` and `stage`, whatever the kind (D-ALATYR-REPEATS-KIND). Nothing else changes: the
requirement's kind, its `issuers` and the session rule for `OBSERVED` hold as for any other. So a
later stage never trusts an earlier stage's self-check or an earlier run's result, and an agent's own
observation never stands in for an independent check.

### Composition

Pipelines compose two ways, and the two never mix (D-ALATYR-COMPOSITION):

| Need | Mechanism | Evidence across it |
|---|---|---|
| Reuse a group of steps inside one stage | `include` of a fragment, expanded at compile time | the stage's own, as for any step |
| Hand off from one stage to the next | a `workflow` of pipelines (§ [The `workflow` domain](#the-workflow-domain)) | only an `INDEPENDENT` attestation |

A pipeline never runs another pipeline as a step. A stage boundary is always a workflow edge, so it is
visible in the data and checked at compile time.

**`include`.** A fragment is a named list of steps with no `id` of its own pipeline:

```yaml
fragment: lint-and-types
steps:
  - id: lint
    role: engineer
    instructions: |
      Run the linter.
    closes_by:
      - {name: lint, kind: observed, binds: content, outcome: pass}
  - id: types
    role: engineer
    after: [lint]
    instructions: |
      Run the type checker.
    closes_by:
      - {name: types, kind: observed, binds: content, outcome: pass}
```

```yaml
id: site
title: Site
steps:
  - id: prepare
    role: author
    instructions: |
      Prepare the front and the back.
    closes_by:
      - {name: prepared, kind: observed, binds: site_tree, outcome: pass}
  - include: lint-and-types
    as: front
    after: [prepare]
    binds:
      content: front_tree            # the fragment's `content` reads `front_tree` here
  - include: lint-and-types
    as: back
    after: [prepare]
    binds:
      content: back_tree
  - id: review
    role: reviewer
    after: [front, back]
    instructions: |
      Review the front and the back together.
    closes_by:
      - {name: review-verdict, kind: independent, binds: site_tree, outcome: pass}
```

- **Expansion.**
  - Each fragment step becomes `<as>.<id>`, here `front.lint`, `front.types`, `back.lint` and
    `back.types`.
  - The fragment's entry steps (no `after` inside it) take the include's `after`.
  - A step that names the include in its `after` follows the fragment's exit steps (those no step
    inside it follows).
  - Evidence names are not prefixed: a fragment states what evidence closes its steps.
  - **`binds` remaps binding kinds** (D-ALATYR-INCLUDE-EVIDENCE). Each fragment requirement bound to a
    kind the map names binds to the mapped kind instead. Instances are told apart by what they check,
    not by where they sit: `front.lint` closes on `lint` at the value of `front_tree`, `back.lint` on
    `lint` at the value of `back_tree`, so one instance's record never closes the other. The same
    check of the same value is legitimately shared.
  - **Partial overlap is allowed** (D-ALATYR-INCLUDE-OVERLAP). If the fragment also checks `config-ok`
    on `config` and neither instance remaps `config`, one record closes that step in both: it is one
    check of one value.
  - Two instances of one fragment with the same effective map are a `duplicate-include` compile error:
    they would close together. The effective map gives every kind the fragment binds its final kind,
    so `content: content` equals leaving `content` out. A map key the fragment does not bind is a compile
    error too.
- **Fragments are passed in**, like everything else: `load(parsed, fragments=...)`. alatyr reads no
  file. A fragment may include another; an include cycle or a depth over 8 is a compile error.
- `render` shows an included group under the include's name, and `tree` reports its steps with their
  expanded ids.

### Calls

```python
def load(parsed: yamlsub.Parsed, *, fragments: Mapping[str, yamlsub.Parsed] = {}) -> Pipeline: ...
    # raises CompileError with every finding
def attest(pipeline: Pipeline, providers: Mapping[str, Provider], context: Context, *,
           workflow: str, stage: str, by: str, written: model.Written | None = None) -> Attestation: ...
def check(pipeline: Pipeline, step: str, providers: Mapping[str, Provider], context: Context) -> Verdict: ...
def may_write(pipeline: Pipeline, write: str, providers: Mapping[str, Provider], context: Context) -> WriteVerdict: ...
def next_steps(pipeline: Pipeline, providers: Mapping[str, Provider], context: Context) -> tuple[Next, ...]: ...
def tree(pipeline: Pipeline, providers: Mapping[str, Provider], context: Context) -> tuple[Verdict, ...]: ...
def render(pipeline: Pipeline) -> str: ...

class StepState(enum.Enum):
    CLOSED = "closed"        # predecessors closed, own requirements met; never an action step
    OPEN = "open"            # predecessors closed, own requirements not met
    BLOCKED = "blocked"      # a predecessor is not closed
    EXHAUSTED = "exhausted"  # in the span of a loop that used every round

@dataclass(frozen=True)
class Missing:
    step: str                # in a workflow, the stage
    evidence: str            # in a workflow, `stage:<id>`
    kind: EvidenceKind       # in a workflow, INDEPENDENT
    reason: str              # pipeline: "absent" | "wrong-kind" | "stale-binding" | "wrong-issuer" | "wrong-scope" | "outcome" | "reopened" | "exhausted"
                             # workflow: "absent" | "wrong-pipeline" | "wrong-issuer" | "stale-binding" | "handed-on"

@dataclass(frozen=True)
class Verdict:
    step: str
    state: StepState
    allowed: bool                    # the step may run now: its state is OPEN or CLOSED
    missing: tuple[Missing, ...]     # what keeps it, or a predecessor, from closing
    round: int                       # failing attempts of its loop in this run; 0 without a loop
    bindings: Pairs                  # the snapshot it was decided on

@dataclass(frozen=True)
class WriteVerdict:
    write: str
    allowed: bool
    step: str | None                 # None when no step allows the write
    verdict: Verdict | None
    bindings: Pairs

@dataclass(frozen=True)
class Ready:
    step: str
    role: str
    instructions: str
    reopened: bool                   # offered again by a failed loop attempt

@dataclass(frozen=True)
class Handoff:
    step: str
    role: str                        # the loop's on_exhausted
    rounds: int
    binding: Binding                 # the value the loop exhausted at; a `resume` binds to it

Next = Ready | Handoff

@dataclass(frozen=True)
class Attestation:                   # a record that a whole stage closed
    pipeline: str                    # the pipeline's id; `<workflow>/<stage>` for an inline one
    digest: str                      # Pipeline.digest: the digest of its compiled form
    stage: str                       # the workflow stage it attests
    scope: Pairs                     # the context's scope: run, session, workflow and stage
    by: str                          # the issuer
    before: Pairs                    # the snapshot the stage was decided on
    after: Pairs                     # the bindings after its write; equal to `before` without one
```

A `Pipeline` carries its `id` and its `digest` (D-ALATYR-PIPELINE-DIGEST): `p1:` and the lowercase hex of
SHA-256 over its compiled form in canonical JSON. The compiled form holds what decisions depend on:

- `{"steps": [...]}`, the steps in pipeline order, includes expanded;
- a step is `{"id", "after", "closes_by", "writes", "loop", "repeats"}`, with every key present, an
  empty list as `[]` and no loop as `null`;
- a requirement is `{"name", "kind", "binds", "outcome", "issuers"}`, and a loop is
  `{"back_to", "on", "rounds", "on_exhausted"}`, with defaults filled in, `on` included;
- `after`, `writes`, `repeats` and `issuers` are sorted, and `closes_by` is sorted by name.

The pipeline's `id` and `title` and a step's `role` and `instructions` are left out. Correcting a typo in an
instruction does not void the attestations of a run, and two declarations that compile to the same
steps share a digest. The price is that a changed instruction to a reviewer does not show in it.

- `check` refuses a step whose chain is not closed. It **names** every missing piece of evidence: the
  step, the name, the kind and the reason.
- `may_write` finds the action step that allows the write and answers as `check` on it: allowed when
  that step is `OPEN`, so every check before it is `CLOSED` (D-ALATYR-WRITE-ALLOW). A write that no
  step allows is refused with `step=None`. A host's hook asks this before an outward write. Inside a
  workflow the host asks `workflow.may_write` instead (D-ALATYR-STAGE-GATE).
- `next_steps` returns a `Ready` for every `OPEN` step and one `Handoff` for every exhausted loop, in
  pipeline order. Several steps come back when branches run side by side.
- Under supervision an agent asks `next_steps` and the hook asks `check`; only outward writes are hard
  gates. An unattended runner picks the next step itself from `next_steps`, so a run cannot skip one,
  and re-asks alatyr after each step instead of trusting its own record.
- **A write is not repeated** (D-ALATYR-REPEAT-WRITE). An action step stays `OPEN` when its write moves
  no value its checks bind to, as publishing does not change `content`, so `next_steps` offers it
  again. A run is one delivery: after a successful `Written` a pipeline used alone is finished, the
  runner stops, and another write needs a new run. In a workflow the runner attests the stage and goes
  on to `next_stages`. The host keeps this rule; alatyr keeps no record of writes.
- Pipeline order is the order of `after` by § [Determinism](#determinism).
- A pipeline that fails to compile raises `CompileError` with every finding and its position in the
  file (D-ALATYR-LOAD-ERRORS). The cases are:

  | Code | Case |
  |---|---|
  | `duplicate-step` | a repeated step id, an expanded one included |
  | `unknown-predecessor` | a name in `after` that no step or include has |
  | `step-cycle` | a cycle outside a loop |
  | `duplicate-write` | a `writes` value two steps claim |
  | `action-predecessor` | an action step used as a predecessor |
  | `writes-with-checks` | `writes` on a step with `closes_by` |
  | `empty-closes-by` | an explicit `closes_by: []` |
  | `duplicate-requirement` | two requirements of one name in a step |
  | `repeats-unknown` | a `repeats` name absent from the step's `closes_by` |
  | `loop-target` | a loop whose `back_to` is not upstream |
  | `loop-on-action` | a loop on an action step |
  | `loop-requirement` | no `on` when the loop step has several requirements, or one that names none of them |
  | `loop-rounds` | `rounds` outside 1 to 100 |
  | `loop-overlap` | a loop span that shares a step with another loop's |
  | `unknown-fragment` | an `include` of a fragment not passed in |
  | `include-cycle`, `include-depth` | fragments that include each other; a depth over 8 |
  | `duplicate-include` | two instances with the same effective map |
  | `include-binds` | a `binds` key the fragment does not bind |
  | `unknown-field`, `missing-field`, `bad-type` | a field fault, such as `rolle: author` or `rounds: two` |

  A compile finding has severity error. Its `subject` is the id of the step, the stage or the relation
  at fault, or `""` for the file as a whole, and its `where` is `<source>:<line>:<column>`.
- `attest` evaluates the stage itself, with the same evaluator, so it cannot be fed verdicts from
  another pipeline or another snapshot (D-ALATYR-ATTEST). `context` is the snapshot the stage's
  writes were decided on, not the state after them: a write moves values such as the head commit,
  and the checks before it hold at the earlier snapshot. It evaluates with `workflow` and `stage` set
  in the scope (D-ALATYR-STAGE-SCOPE) and refuses a context whose scope names others. It refuses unless
  (D-ALATYR-STAGE-WRITE):
  - the pipeline has at most one action step, and that step declares `writes`;
  - every step with `closes_by` is `CLOSED` at `context`;
  - with an action step, `written` is one `Written` of one of its writes whose `before` equals
    `context.bindings`, whose `scope` is the scope `attest` evaluates in and whose `pipeline` is this
    pipeline's digest, so a write of another stage or pipeline is not taken for its own
    (D-ALATYR-WRITE-RESULT); without one, `written` is `None`.

  `after` is `written.after`: the snapshot with the values the write itself reports, so the next stage
  binds to what the write produced, such as the new commit, not to what it started from and not to
  what someone else changed since. Without a write, `after` equals `before`. A second write in one
  stage would run on a snapshot no check of the stage saw, so a pipeline that writes twice is split
  into two stages. `attest` writes nothing: the stage's runner stores the record, and the workflow
  reads it (§ [The `workflow` domain](#the-workflow-domain)).

## Domains and adapters

A domain builds a typical task over the core and holds its general implementation. Its adapters give
that implementation a concrete form (D-ALATYR-LAYERS). There are two kinds of adapter:

- **a tool adapter** knows one outside tool, such as git, and is the only code that runs it;
- **a usage adapter** implements one usage model by composing domains, and gets every tool it needs
  passed in.

No adapter is named after a consumer product. A product's own configuration — akmon's pipeline YAML,
its roles, its evidence providers — stays in the product (§ [Appendix](#appendix-use-cases-over-the-core)).
The details below are decided (D-ALATYR-BINDING).

### The `workflow` domain

A graph of stages, each a pipeline, joined by hand-offs (D-ALATYR-COMPOSITION, D-ALATYR-STAGE).

```yaml
id: delivery
title: Delivery
stages:
  - id: develop
    binds: commit                    # the binding kind the hand-off carries; every stage has one
    pipeline: pre-commit             # a pipeline passed in by id
  - id: ci
    after: [develop]
    binds: commit
    pipeline:                        # or one written inline; one step is a valid stage
      steps:
        - id: ci
          role: ci
          instructions: |
            CI runs the whole suite at the head commit.
          closes_by:
            - {name: ci, kind: independent, binds: commit, outcome: pass}
  - id: release
    after: [ci]
    binds: commit
    pipeline: release
```

```python
class Attestations(Protocol):
    def read(self, stage: str, context: Context) -> tuple[pipeline.Attestation, ...]: ...

def load(parsed: yamlsub.Parsed, *, pipelines: Mapping[str, Pipeline]) -> Workflow: ...
def stages(workflow: Workflow, attestations: Attestations, context: Context) -> tuple[StageVerdict, ...]: ...
def next_stages(workflow: Workflow, attestations: Attestations, context: Context) -> tuple[str, ...]: ...
def may_write(workflow: Workflow, stage: str, write: str, attestations: Attestations,
              providers: Mapping[str, Provider], context: Context) -> StageWriteVerdict: ...
def render(workflow: Workflow) -> str: ...

class StageState(enum.Enum):
    CLOSED = "closed"        # its own attestation links and is current or handed on
    OPEN = "open"            # not CLOSED, and every upstream stage hands on the current value
    BLOCKED = "blocked"      # not CLOSED, and an upstream stage does not

@dataclass(frozen=True)
class StageVerdict:
    stage: str
    state: StageState
    writable: bool                   # the stage may write now (D-ALATYR-STAGE-RUN)
    missing: tuple[Missing, ...]     # what keeps the stage from closing or from writing
    bindings: Pairs

@dataclass(frozen=True)
class StageWriteVerdict:
    stage: StageVerdict
    write: pipeline.WriteVerdict | None   # None when the stage is not writable
    allowed: bool                         # the stage is writable and its pipeline allows the write
    bindings: Pairs
```

- **An edge is a hand-off.** `after: [ci]` means the stage starts only when stage `ci` hands on the
  current value.
  Nothing observed in an earlier stage crosses it, by construction: the workflow reads attestations,
  never a stage's evidence.
- **An attestation matches** a stage (D-ALATYR-ATTEST, D-ALATYR-STAGE-RUN) when its `pipeline` and
  `digest` are those of the stage's pipeline, its `stage` is the stage's id, its scope names
  this workflow and the context's `run`, and its `by` is one the stage's `attested_by` names (any
  issuer when the field is absent). The stage's attestation is the last matching one that links to
  the chain (D-ALATYR-LAST-LINK), in the order `read` returns, which is the order the host recorded them. If none links, the stage has
  none. A CI that runs on every push also passes on the commit `release` made; that attestation does
  not link to `develop`'s and is passed over, so the finished delivery stays finished.
  alatyr cannot authenticate an issuer; the host's `Attestations` store answers for who wrote a record. A new run therefore starts with no stage attested, which is how a
  second delivery begins.
- **A hand-off is checked as a chain** (D-ALATYR-HANDOFF-CHAIN). The evaluator walks the stages in
  workflow order:
  1. an attestation of a stage *links* when it matches, every upstream stage's attestation links, and
     its `before` value of the stage's `binds` equals the `after` value of that key in each upstream
     stage's attestation; for a root stage every matching attestation links;
  2. an attestation is *handed on* when a downstream stage's attestation links to it;
  3. a stage *hands on the current value* to a downstream stage when its attestation links and its
     `after` value of the downstream stage's `binds` equals the context's current value.
- **A stage's state** (D-ALATYR-STAGE-GATE, D-ALATYR-STAGE-RUN):
  1. `CLOSED` — its attestation links and is either handed on or current: its `after` value of the
     stage's `binds` equals the context's current value;
  2. `OPEN` — otherwise, when every upstream stage hands on the current value; a root stage has none,
     so it is `OPEN`;
  3. `BLOCKED` — otherwise.

  Inside an open stage the runner asks the pipeline's own calls, such as `next_steps` and `check`.
- **What `missing` says.** For each upstream stage that does not hand on the current value, and for the
  stage's own attestation when it is `OPEN`, the records pass these filters in turn, and the reason is
  the first that leaves none:

  | Filter | Keeps | Reason |
  |---|---|---|
  | place | attestations of this workflow, run and stage | `absent` |
  | pipeline | of the stage's pipeline id and digest | `wrong-pipeline` |
  | issuer | by one of `attested_by`, if the stage has it | `wrong-issuer` |
  | value | that link and whose `after` is the current value | `stale-binding` |

  A stage whose own attestation the next stage has consumed gets `handed-on` for itself
  (D-ALATYR-CONSUMED-REASON): nothing can be supplied, and another write needs a new run. When a
  stage is not writable, `WriteRefused` carries this list, and when it is, the pipeline's.
- **When a stage may write** (D-ALATYR-STAGE-RUN). A stage is *writable* when every upstream stage hands
  on the current value and its own attestation, if it has one, is not handed on. It need not be
  `OPEN`: a stage that has closed may write again until the next stage has consumed its result. On
  the example above:

  | Situation in one run | `develop` | `ci` | `release` | Who may write |
  |---|---|---|---|---|
  | `develop` made `C1` | `CLOSED` | `OPEN` | `BLOCKED` | `develop` |
  | CI failed on `C1`, so nothing attests it | `CLOSED` | `OPEN` | `BLOCKED` | `develop`: the fix `C2`, which `ci` then reads |
  | `ci` attested `C1` | `CLOSED` | `CLOSED` | `OPEN` | `release` |
  | `release` made `C2` | `CLOSED` | `CLOSED` | `CLOSED` | none; the delivery is done |
  | someone else commits `C3` after `release` | `CLOSED` | `CLOSED` | `BLOCKED` | none: CI never saw `C3` |
  | someone else commits `C3` between `ci` and `release` | `CLOSED` | `BLOCKED` | `BLOCKED` | none |

  In the last two rows, and when a stage fails after its upstream was consumed, the delivery starts
  again as a new run: `develop` commits on the current head and the chain follows. That a small foreign
  change costs a whole new delivery is the price of never writing on an unchecked value.
- **A write inside a workflow** is asked through `may_write`. It refuses unless the stage is writable,
  then answers with the stage pipeline's `may_write`. Asking `pipeline.may_write` directly skips the
  upstream check, so a host that runs a workflow gates through this call or
  `workflow/adapters/write_gate`.
- **`next_stages`** returns the `OPEN` stages, in workflow order. A return to a closed stage, such as
  `develop` after a failed CI, is the host's choice, so it is not offered there.
- **The same evaluator.** States are computed iteratively in workflow order as for steps
  (D-ALATYR-CLOSED), with no loops: a workflow is acyclic, and a cycle is a compile error.
- **Nodes are pipelines only.** A workflow inside a workflow is not supported yet; it can be added
  later without changing a stage's contract.
- **Each stage has its own scope** (D-ALATYR-STAGE-SCOPE). `may_write` asks the stage's pipeline with
  `workflow` and `stage` set in the context's scope; a runner that asks the pipeline's other calls
  inside a stage passes the same keys, and the host records the stage's evidence under it.
- A stage's fields are `id`, `pipeline`, `after`, `binds` (required: the binding kind its hand-off
  carries) and `attested_by` (optional, the issuers whose attestation counts).
- Compile errors:
  - an unknown pipeline (`unknown-pipeline`), a repeated stage id (`duplicate-stage`), an unknown
    predecessor (`unknown-predecessor`), a cycle (`stage-cycle`);
  - a field fault (`unknown-field`, `missing-field`, `bad-type`), a stage with no `binds` included
    (D-ALATYR-STAGE-RUN);
  - two stages with different `binds` (`mixed-binds`, D-ALATYR-STAGE-BINDS). If `develop` handed on a
    commit, `scan` checked an image and `release` bound to the commit again, a foreign commit that
    leaves the image as it was would pass `scan` and reach `release` unchecked. A delivery of both
    binds every stage to a kind whose value names both;
  - a stage whose pipeline has more than one action step or an action step without `writes`
    (`stage-writes`, D-ALATYR-STAGE-WRITE);
  - a stage whose pipeline has an action step that some step with `closes_by` does not precede,
    directly or through others (`check-beside-write`, D-ALATYR-STAGE-CHECKS). An optional check has no form here: it is
    left out of the stage's pipeline;
  - a stage whose pipeline writes and that is parallel to another stage, that is, neither comes
    after the other (`parallel-write`, D-ALATYR-STAGE-SHAPE). After its write the other stage could
    never link to their common upstream, and a stage that joins two writes could not link to both.
    `publish` and `deploy` after `build` are written as `build`, `publish`, `deploy` in a row.

### The `versioning` domain

Editions of one entity, over the core (D-ALATYR-VERSIONS). The surface below is decided
(D-ALATYR-VERSIONING).

```python
@dataclass(frozen=True)
class Scheme:
    relation: str                    # the consumer's relation from a newer edition to an older one
    revision_attr: str               # the node attr that holds an edition's revision
    revisions: tuple[str, ...]       # every revision, oldest first: the order is the consumer's

@dataclass(frozen=True)
class History:
    editions: tuple[str, ...]        # oldest first
    findings: tuple[Finding, ...]    # version-fork, version-missing

@dataclass(frozen=True)
class Projection:
    graph: Graph
    findings: tuple[Finding, ...]

class VersionError(Exception):
    finding: Finding

def history(graph: Graph, node: str, scheme: Scheme, *, view: View = View()) -> History: ...
    # every edition of the entity `node` belongs to
def current(graph: Graph, node: str, scheme: Scheme, *, as_of: str,
            view: View = View()) -> str | None: ...
    # the newest edition whose revision is not after `as_of`; raises VersionError
def as_of(graph: Graph, scheme: Scheme, revision: str, *, view: View = View()) -> Projection: ...
    # the graph as it existed at `revision`
```

- **Revisions are opaque.** alatyr knows no revision format. Their order is the tuple the consumer
  passes, so a git history, release numbers and dates all work the same way. A revision the tuple does
  not hold raises `CallRefused` `unknown-revision`.
- **The view comes first** (D-ALATYR-VIEW-DEFAULT). The three calls read `served(graph, view)`, so a
  hidden edition is not listed, is never the current one and makes no fork, and a `PROPOSED`
  `supersedes` edge counts for nothing.
- **A fork is a finding** (D-ALATYR-VERSION-RESULTS). Two editions that supersede the same one, or an
  edition with no `revision_attr`, is a `version-fork` or `version-missing` finding. `history` and
  `as_of` return it beside their answer; `current` raises `VersionError` carrying it, since it has no
  single answer for that entity.
- **`as_of` removes what did not exist yet.** It drops every edition whose revision is after
  `revision`, with its edges, and keeps every earlier edition as a historical node. An edge that cites
  a superseded edition therefore still has both ends, and no edge dangles. Which edition was current
  is `current`'s question; "only the current editions" is `as_of` followed by `current` per entity.
  Queries then run on `Projection.graph`.

### The `binding` domain

The current values of bound state, and a write guarded on them (D-ALATYR-WRITE-BINDING,
D-ALATYR-SNAPSHOT).

```python
class Source(Protocol):
    kinds: tuple[str, ...]                  # the binding kinds it owns
    def read(self) -> Pairs: ...            # their current values

class Moved(Exception):
    kind: str
    expected: str
    actual: str

@dataclass(frozen=True)
class Produced(Generic[T]):                 # in `model`: what a write operation returns
    result: T                               # the operation's own answer, e.g. the new commit
    moved: Pairs                            # the new value of every binding kind it changed

@dataclass(frozen=True)
class Written(Generic[T]):                  # in `model`: a core value type (D-ALATYR-IMPORTS)
    write: str                              # the write's name, as in a step's `writes`
    scope: Pairs                            # the scope the write was decided in
    pipeline: str                           # the digest of the pipeline that allowed it; opaque here
    before: Pairs                           # the snapshot the write was decided on
    after: Pairs                            # `before` updated by the operation's `moved`
    observed: Pairs | None                  # the same sources, read again after the write; None when
                                            # a source raised then
    result: T                               # Produced.result

def context(sources: Iterable[Source], *, scope: Pairs) -> Context: ...
    # one snapshot from every source; a kind two sources own is refused (`source-overlap`)
def guarded(context: Context, sources: Iterable[Source], write: str,
            operation: Callable[[Pairs], Produced[T]], *, pipeline: str = "") -> Written[T]: ...
    # re-reads every source, raises Moved if any kind differs from context.bindings, then runs
    # operation(context.bindings) and reads the sources again for `observed`
```

- **The whole snapshot is re-read** (D-ALATYR-WRITE-OP). Every kind in `context.bindings` must be owned by one
  of `sources`, or `guarded` raises `CallRefused` `source-missing` before writing; a source the verdict depended on cannot be left
  out. The operation receives the bindings it was allowed on, so it writes exactly what was checked
  rather than re-reading state of its own.
- **The operation reports what it changed** (D-ALATYR-WRITE-RESULT). Only the write knows its own
  result. If someone commits `C3` right after the operation made `C2`, `after` says `C2` and `observed`
  says `C3`: the stage is attested for `C2`, and the next stage finds the head moved. A failure of the
  second read does not lose the record of a write that has already happened: `observed` is then
  `None`. alatyr trusts the operation's report; a wrong `moved` is a defect of the operation.
- **`sources` is read more than once**, so `context`, `guarded` and both `write_gate` adapters turn it
  into a tuple on entry, and a one-shot iterator is accepted.
- `guarded` narrows the race between the check and the write but cannot close it in general. A tool
  adapter that can make the write itself conditional, such as a compare-and-swap, does so, and that
  is the only guarantee.

### `binding/adapters/git`

```python
class GitSource(Source):                    # kinds: ("commit", "tree", "change", "ref")
    def __init__(self, repo: str): ...      # commit: `git rev-parse HEAD`, tree: `git write-tree`,
                                            # change: "<commit>/<tree>", ref: `git symbolic-ref HEAD`,
                                            # e.g. "refs/heads/main", or "" for a detached head
def check_index(repo: str, expected: Pairs) -> None: ...
    # a preliminary check for a hook inside `git commit`: raises Moved if the head, the index or the
    # branch moved
def commit(repo: str, expected: Pairs, message: str) -> Produced[str]: ...
    # commits exactly the expected tree on the expected parent with `git commit-tree`, then moves the
    # expected branch with `git update-ref <ref> <new> <expected commit>`, which fails if that branch
    # moved; returns the new commit, with `commit` and `change` as moved
def checkout_tree(repo: str, tree: str, dest: str) -> None: ...
    # writes the files of `tree` into the empty directory `dest`, apart from the working copy and
    # the index, through a temporary index file, `git read-tree` and `git checkout-index --all` with
    # GIT_WORK_TREE set to `dest`

class GitStateError(Exception):
    state: str                              # "unborn" | "rebase" | "merge" | "cherry-pick" | "unmerged" | "detached"
```

- The binding kinds get their meaning here: `tree` is the staged index, `commit` the head, `ref` the
  checked-out branch, and `change` the pair of head and index, which is what a staged diff is. A check of the tree alone, such as tests,
  binds to `tree`. A review of the staged diff binds to `change`: the same index over a moved head is a
  different diff. Neither binds to the commit it gates (§ [A.1](#a1-a-pre-commit-pipeline)).
- **Evidence bound to `tree` is produced on that tree** (D-ALATYR-INDEX-RUN). A check that binds to
  `tree`, such as tests, runs in a directory `checkout_tree` filled with that tree, not in the working
  copy: unstaged edits there would make a `pass` describe something other than what is committed. A
  check that needs untracked build artefacts or an environment prepares them in that directory.
  - With `GIT_WORK_TREE` set to `dest`, git takes `.gitattributes` from the tree, so an unstaged one in
    the working copy changes nothing.
  - The repository's git configuration still applies: a smudge filter or `core.autocrlf` changes the
    files as it does in any checkout. A filter that reads the working copy or the network can make a
    `pass` describe something else, and a host that uses one answers for it.
- **`commit` is the guarantee** (D-ALATYR-WRITE-OP). It writes the verified tree on the verified
  parent, and compare-and-swap on the branch refuses if it moved. It takes a message besides the
  bindings, so a runner registers a closure over it for its commit write in `write_gate.write`:
  `lambda expected: git.commit(repo, expected, message)`.
- **The branch is named, not followed** (D-ALATYR-GIT-REF). `git update-ref HEAD` would move whatever
  branch is checked out at that moment. After a switch to another branch at the same commit, `commit`,
  `tree` and `change` are all unchanged, so only `ref` tells the two apart.
  The guard holds from the snapshot to the write (D-ALATYR-REF-SCOPE). If someone switches branches at
  the same commit and index after the review and before `write_gate.write` takes its snapshot, the
  commit goes to the new branch: what was checked is what is committed. A pipeline for which the
  branch matters adds a requirement that binds to `ref`.
- **States it refuses.** During an unfinished merge, cherry-pick or rebase, `commit` and `check_index`
  raise `GitStateError`: `commit` writes one parent, so a merge would be recorded without its second
  one. They refuse a detached head too, which has no branch to name, and an index with
  unresolved conflicts (`unmerged`), as a `git stash pop` can leave. `git write-tree` fails on such an
  index, so `GitSource.read` raises `GitStateError` for it as well and `write_gate` refuses at its
  first read. When several states hold, the first in the order `unborn`, `rebase`, `merge`,
  `cherry-pick`, `unmerged`, `detached` is named: a rebase detaches the head too. Merges through the gate can be
  added later.
- **The first commit is made by hand** (D-ALATYR-FIRST-COMMIT). In a repository with no commit there is
  no parent to compare with, so `GitSource.read`, `commit` and `check_index` raise `GitStateError`
  `unborn`.
- **`check_index` only narrows the window.** git builds the commit from the index after the
  `pre-commit` hook returns, so a change between the hook's check and git's own write is not seen.
  A host that needs the guarantee commits through `commit`, not through `git commit` with a hook.
- Its tests run against a temporary repository; it is not part of the conformance corpus.

### `pipeline/adapters/write_gate`

The usage model "ask before an outward write, then write guarded", for a hook or a runner
(D-ALATYR-WRITE-DISPATCH).

```python
def gate(pipeline: Pipeline, write: str, providers: Mapping[str, Provider],
         sources: Iterable[Source], *, scope: Pairs) -> WriteVerdict: ...
    # a read-only preview: one snapshot from the sources and may_write on it; writes nothing
def write(pipeline: Pipeline, write: str, providers: Mapping[str, Provider],
          sources: Iterable[Source], operations: Mapping[str, Callable[[Pairs], Produced[T]]], *,
          scope: Pairs) -> Written[T]: ...
    # takes one snapshot, asks may_write on it, and raises WriteRefused unless it is allowed and
    # `operations` holds the write; then binding.guarded(context, sources, write,
    # operations[write], pipeline=pipeline.digest) on the same snapshot

class WriteRefused(Exception):               # in `alatyr.pipeline`, for both write gates
    write: str
    reason: str                             # "not-allowed" | "no-step" | "no-operation"
    missing: tuple[Missing, ...]            # the evidence or attestations missing, for "not-allowed"
```

- **One call decides and writes.** The evidence is read when the write runs, so a `fail` recorded
  after a preview voids the write even though no binding moved. The host registers its operations by
  write name, so it cannot hand a verdict for one write to the operation of another, and no verdict
  is passed in to be forged. The window left between the provider read and the compare-and-swap is
  the one D-ALATYR-SNAPSHOT accepts.
- It knows no tool: the sources and the operation are passed in. With `GitSource` and a
  closure over `binding.adapters.git.commit` it is a pre-commit gate; with other sources it gates another write.
- The `Written` it returns carries the scope and the pipeline's digest. Inside a workflow the stage's
  own `write` sets `workflow` and `stage` in that scope, and its `Written` is what `pipeline.attest` takes, so an
  attestation names the value its own write produced (D-ALATYR-ATTEST).
- **Evidence providers stay the consumer's.** What counts as passing tests or a review is the
  consumer's business logic.

### `workflow/adapters/write_gate`

The same usage model for a write inside a workflow stage (D-ALATYR-STAGE-GATE,
D-ALATYR-WRITE-DISPATCH).

```python
def gate(workflow: Workflow, stage: str, write: str, attestations: Attestations,
         providers: Mapping[str, Provider], sources: Iterable[Source], *,
         scope: Pairs) -> StageWriteVerdict: ...
    # a read-only preview: one snapshot and workflow.may_write on it
def write(workflow: Workflow, stage: str, write: str, attestations: Attestations,
          providers: Mapping[str, Provider], sources: Iterable[Source],
          operations: Mapping[str, Callable[[Pairs], Produced[T]]], *,
          scope: Pairs) -> Written[T]: ...
    # sets `workflow` and `stage` in the scope (D-ALATYR-WORKFLOW-ID), asks workflow.may_write on one
    # snapshot,
    # raises WriteRefused unless allowed and registered, then binding.guarded as above
```

- A host uses one of the two gates for a given write: this one when the pipeline runs as a stage of a
  workflow, the pipeline's one when it runs alone.

## Rendering and reports

| Form | Function | Notes |
|---|---|---|
| Pipeline prose | `pipeline.render(pipeline)` | headings per step: role, predecessors, the evidence that closes it, the writes it allows, its loop (`back_to`, `rounds`, `on`, `on_exhausted`) and `repeats`, then its instructions verbatim |
| Findings | `report.text(findings)`, `report.json(findings)` | sorted as in § [Determinism](#determinism), one line per finding with its location |
| Node card | `report.card(graph, node, *, relations, depth, view=View())` | neighbours grouped by relation and direction, one support per neighbour with its origin |
| Stable dump | `report.dump(graph, *, view=View()) -> bytes` | jsonl in the form of § [JSON forms](#json-forms), byte-identical for an identical graph whatever the order of declarations; the host writes it, and only when the bytes changed |
| Diff | `report.diff(d)` | renders a `query.diff` result: what a change added, removed or re-pointed |
| Explorer | `report.html(graph, *, view=View())` | one self-contained file, no network: an inline script and the graph as JSON in a `<script type="application/json">`, where `<`, `>` and `&` are written `\u003c`, `\u003e` and `\u0026` (D-ALATYR-HTML-EMBED). The data parses to the same values as the dump, and its bytes differ |

**Generated regions.** A render lands in a host's document between markers:

```markdown
<!-- alatyr:begin pipeline/pre-commit -->
… generated …
<!-- alatyr:end pipeline/pre-commit -->
```

- Every render ends in `\n`, so it can be a region's body as is (D-ALATYR-BODY-END).
- `alatyr.regions` provides `regions(text, *, allowed, required=()) -> tuple[Region, ...]` and
  `replace(text, region_id, body, *, allowed) -> str`, with the fence and marker rules of § [Digest](#digest).
  The host reads and writes the file. A region is

  ```python
  @dataclass(frozen=True)
  class Region:
      id: str
      begin: int       # the line of its begin marker, from 1
      end: int         # the line of its end marker
      body: str        # the lines between them, with `\n` line ends
  ```

- The digest of a document whose part sets `regions` excludes the regions it allows, so regenerating a region does not move a
  reviewed document to `changed-after-review`.
- The host's check covers every region in the document. A region whose id the host does not allow is
  a finding, and so is a region that differs from a fresh render (`region-stale`) and a mandatory
  region the document lacks (`region-missing`).

## The data format

Declarations are YAML (D-ENGINE-FORMAT). The standard library has no YAML reader, and a dependency
would break the stdlib-only rule.

**A strict subset with alatyr's own loader, `alatyr.yamlsub`** (D-ALATYR-YAML (a)).

- **What the subset holds:**
  - block mappings and block sequences;
  - flow sequences and flow mappings whose items are scalars, including the empty `[]` and `{}`;
  - the block scalars `|`, `|-`, `>` and `>-`;
  - plain, single-quoted and double-quoted scalars;
  - comments.
- **What it refuses** (D-ALATYR-YAML-STRICT):
  - anchors, aliases, tags, multiple documents, merge keys and complex keys;
  - a flow collection nested in a flow collection;
  - a duplicate key;
  - an empty value (`key:` with nothing after it; write `key: ""`);
  - tab indentation;
  - the chomping indicator `+` and explicit indentation indicators;
  - a plain or quoted scalar that goes on to the next line; a long text is a block scalar
    (D-ALATYR-YAML-GRAMMAR);
  - a flow collection over several lines, and a trailing comma in one;
  - a document marker, `---` or `...`, a single leading one too;
  - a mapping inside a flow sequence, `[a: b]`.

  A sequence may stand at the same indent as its key or deeper; both are common, and both read alike.
  A file outside the subset fails with its line, column and the construct.
- **Scalars and block scalars:**
  - Double-quoted scalars accept the escapes `\\ \" \/ \b \f \n \r \t \uXXXX` and no others.
  - `#` starts a comment at the start of a line or after whitespace, outside quotes and
    block scalars. Inside a block scalar it is text, so a Markdown heading in `instructions` stays.
  - `>` folds as YAML does: a single line break becomes a space, an empty line becomes a line break,
    and more-indented lines keep their breaks.
- **Every scalar is read as a string, numbers included.** The loader does not guess types: `rounds: 2`
  is read as `"2"`, `enabled: no` as `"no"`, `version: 1.10` as `"1.10"`. **The schema types a field**:
  the pipeline schema declares `rounds` an integer, so `"2"` becomes `2`, and `rounds: two` fails with
  the line, the field and the expected type. A field the schema declares a string keeps `"1.10"` as
  written — it never becomes the float `1.1`, and `no` never becomes `False`. A person writes numbers
  plainly, without quotes; quoting changes nothing.
- **Numbers and booleans.**
  - An `int` field accepts `0|-?[1-9][0-9]*` within ±(2⁵³ − 1), the range both twins hold exactly.
  - There is no `float` field (D-ALATYR-CORPUS-TYPES): the twins format and round floats differently.
    A consumer that needs a decimal declares a `str` field and converts it itself.
  - A `bool` field accepts `true` and `false` only.
- Every file in the subset is valid YAML, so an editor and a full YAML parser read its structure the
  same way. A development-only test parses the corpus with a full parser, with implicit typing turned
  off, and compares the structure.
- The JavaScript twin implements the same subset and the same typing against the same corpus.

Rejected: a YAML library as a dependency (the package would no longer be stdlib-only, the scalar
typing would be the library's, and the twin would need another library with other edge cases); an
optional extra that uses a full library when installed (two readings of one file — what the
conformance corpus exists to prevent); nested flow collections (a second grammar for what block form
already says).

### The subpackage `alatyr.yamlsub`

The loader is a subpackage of its own (D-ALATYR-YAML-SUBPACKAGE), so a consumer reads and writes its
own files in the same subset with the same typing — akmon its configuration and records, azvedi its
study contract — without a YAML dependency and without importing the graph.

```
alatyr/
  yamlsub/
    __init__.py      # the public surface below, in __all__
    _reader.py       # line scanner and block/flow parser
    _writer.py       # canonical emitter
    _fields.py       # field typing
```

```python
Value = str | list["Value"] | dict[str, "Value"]   # a mapping is ordered; the JS twin uses a Map
Path = tuple[str | int, ...]                     # keys and indices from the root

@dataclass(frozen=True)
class Position:
    source: str
    line: int                                    # from 1
    column: int                                  # from 1, in code points

@dataclass(frozen=True)
class Parsed:
    value: Value                                 # plain strings, lists and dicts, keys in file order
    source: str
    def where(self, path: Path) -> Position: ... # the position of the node at `path`

def parse(text: str, source: str = "<string>") -> Parsed: ...
def emit(value: Value) -> str: ...                              # canonical subset text
def typed(parsed: Parsed, path: Path, field: Field) -> object: ... # the node at `path` to its declared type

@dataclass(frozen=True)
class Field:
    kind: str                                    # "str" | "int" | "bool" | "list" | "map" | "record"
    item: Field | None = None                    # the item of a list or a map
    fields: tuple[tuple[str, Field], ...] = ()   # the fields of a record
    required: bool = True
    default: object = None                       # what an absent optional field types to

class SubsetError(ValueError):
    source: str
    line: int
    column: int
    construct: str       # what was refused or expected, e.g. "anchor", "tab indentation", "int"
```

- **`parse`** returns the plain value, with keys in file order, and a position table by path. It does
  no typing.
- **`typed`** converts by the declared field:
  - `"2"` to `2` for `int`, and `"true"`/`"false"` only for `bool`;
  - a `record` types each declared field, gives an absent optional field its `default`, and refuses
    an unknown key.

  Otherwise it raises `SubsetError`, which names the source, the line and column of the exact node
  (from `parsed.where(path)`), the field and the expected type. Two equal scalars on different lines
  are told apart by their paths.
- **`emit`** writes the canonical form:
  - two-space indentation and keys in the given order;
  - a sequence under a key is indented by two more; a collection inside a sequence starts on the line
    of its dash; an empty collection is `[]` or `{}`, and any other is written in block form;
  - a scalar, a key too, takes the first form that fits (D-ALATYR-EMIT-QUOTE):
    1. a **block scalar**, for a value with a line break, when its first line that is not empty does
       not start with a space, it ends with no line break (`|-`) or with exactly one after some other
       character (`|`), and it holds no control character but `\n` and none of U+2028, U+2029 and
       U+FEFF. An empty line in it is written with no spaces. A key never takes this form;
    2. a **plain scalar**, when the whole value matches
       `[A-Za-z0-9_/][A-Za-z0-9_./@+-]*( [A-Za-z0-9_./@+-]+)*`;
    3. a **double-quoted scalar** otherwise. `\\`, `\"`, `\b`, `\f`, `\n`, `\r` and `\t` take their short
       escapes; the other control characters, U+2028, U+2029 and U+FEFF are written `\uxxxx` in
       lowercase hex; every other character is written as itself.

  The rule quotes more than YAML needs, Cyrillic text for example, and in exchange both twins write
  the same bytes without asking the parser.

  `parse(emit(v)).value == v` holds for every value of Unicode scalar values. `emit` is what a consumer uses to
  write a stamp or a generated file.
- **Unicode and positions** (D-ALATYR-YAML-UNICODE).
  - Input is valid UTF-8 without a BOM. Line breaks are `\n` or `\r\n`; a lone `\r` is refused.
  - A `\uXXXX` high surrogate followed by a `\uXXXX` low surrogate is one code point. A lone
    surrogate, escaped or not, is refused.
  - Lines and columns count from 1; a column counts code points from the start of the line.
  - A mapping is ordered. Python's `dict` keeps the order; the JS twin uses a `Map`, because a plain
    object moves keys such as `"10"` and `"2"`. The corpus compares mappings as ordered lists of
    pairs.
- The subpackage keeps its own conformance cases (`conformance/yamlsub/`): text in, parsed value and
  positions out, and the refusals with their line, column and construct. Every YAML example in this
  design is one of its cases, read by both loaders. The JavaScript twin has the
  same subpackage and passes the same cases.
- The core takes already-parsed values, so a consumer that parses another way can still call it.

## Packaging

- `pyproject.toml` with `dependencies = []`; development tools (pytest, ruff, a type checker) in a
  development group only.
- **The Python floor is 3.11** (D-ALATYR-PYFLOOR): no syntax and no standard-library API newer than
  it. The manifest says `>=3.12` for now, because the development group pins akmon, which needs 3.12,
  and uv resolves the group within the project's range. The code keeps to 3.11.
- The public surface is `alatyr.__all__` plus the module-level functions above; anything with a leading
  underscore is private.
- Versioning is semver from `0.1.0`; the minor version moves on any change of the public surface while
  `0.x`.
- **The JavaScript twin** (second pass) is an ES module package with no runtime dependency, the same
  module split and the same answers. **One conformance corpus** binds the two. Both implementations
  run every case; a case one of them fails is a defect, never a documented difference.
  - **A case** is `conformance/<case>/case.json` (D-ALATYR-CORPUS-FORMAT) beside its input files.
    `inputs` names the files; `steps` lists `{call, args, context: {bindings, scope}, expect}`.
    Inputs are YAML only where they are YAML in real use: pipelines, fragments, workflows, the
    ontology. Nodes and edges, evidence, stamps and expectations are JSON in the forms of
    § [JSON forms](#json-forms).
  - **References** (D-ALATYR-CORPUS-REFS). `{"$step": n}` is the result of step `n`, counted from 0, and
    `{"$input": name}` is an input file, parsed by `yamlsub` or as JSON. Keys that start with `$` are
    reserved for the runner.
  - **Fakes** stand for what a consumer passes in, each with a listed sequence of answers:
    `{"$provider": [records, …]}`, `{"$attestations": [{stage: records, …}, …]}`, `{"$source": {"kinds": […], "reads": [{…}, …]}}` and
    `{"$operation": {"result": …, "moved": {…}}}`. Each read takes the next entry, an
    entry `{"$raises": true}` makes that read or operation fail, and a read past the end fails the case. So a case can record a `fail`, or move a binding, between a preview and a
    write.
  - **Adapters.** Usage adapters are in the corpus, since they are pure code both twins have. Tool
    adapters are not: each language tests its own against the real tool.

    ```json
    {
      "inputs": ["ontology.yaml", "nodes.json"],
      "steps": [
        {"call": "ontology.load", "args": {"parsed": {"$input": "ontology.yaml"}}},
        {"call": "build.build",
         "args": {"declarations": {"$input": "nodes.json"}, "ontology": {"$step": 0}}},
        {"call": "query.order",
         "args": {"graph": {"$step": 1, "$field": "graph"}, "relation": "after"},
         "expect": {"value": ["step/tests", "step/review"]}}
      ]
    }
    ```

    `$field` takes one field of the result. `context` and `expect` are left out where a step has none.
  - **An expectation** is `{"value": …}` in canonical JSON, or `{"error": {"type": …, …fields}}`
    compared by type and fields, never by message.
  - **The typed errors.** This table is their single owner (D-ALATYR-CORPUS-TYPES); a section that
    raises one names it and links here.

    | Type | Fields | Raised by |
    |---|---|---|
    | `CompileError` | `findings` | `pipeline.load`, `workflow.load`, `ontology.load`, wrong types and unknown fields included; `build` and `names_in` for an ambiguous alias |
    | `SubsetError` | `source`, `line`, `column`, `construct` | `yamlsub.parse`; `yamlsub.typed` and `load_stamp` |
    | `UnicodeInputError` | `path` | any public core call given a string with a lone surrogate (D-ALATYR-UNICODE-INPUT) |
    | `RegionError` | `code`, `line` (null for `region-missing`), `id` | `regions`, `replace`, `digest` |
    | `CycleError` | `cycle`, a `Cycle` | `query.order` |
    | `BranchLimitError` | `relation`, `component` (its sorted nodes) | `query.order` |
    | `DateError` | `path`, `value` | any call that takes a view, for its `at` |
    | `PipelineDefect` | `steps` | the step evaluator, when its order misses a step |
    | `CallRefused` | `call`, `reason`, `value` | a call refused for its arguments; the reasons are below |
    | `EvidenceConflict` | `name` (the node's id for a stamp), `seq` | reading evidence; `node_state` |
    | `ProviderMissing` | `name` | a pipeline call whose requirement, or whose loop (`loop:<step id>`), has no provider |
    | `DigestMissing` | `node` | `node_state`, `basis` |
    | `VersionError` | `finding` | `versioning.current` |
    | `Moved` | `kind`, `expected`, `actual` | `binding.guarded`, `write` of both `write_gate` adapters, `check_index`, `commit` |
    | `GitStateError` | `state` | `check_index`, `commit`; `GitSource.read` in a repository with no commit or with an unmerged index |
    | `WriteRefused` | `write`, `reason`, `missing` | `write` of both `write_gate` adapters |
  - **The reasons of `CallRefused`** (D-ALATYR-CALL-ERRORS). `value` is the argument at fault, as a string:

    | `reason` | `value` | When |
    |---|---|---|
    | `scope-missing` | the key | a pipeline or workflow call whose scope lacks `run` or `session` |
    | `binding-missing` | the binding kind | the context has no value of a kind a requirement or a stage binds |
    | `unknown-step`, `unknown-stage` | the id | the pipeline or the workflow has none of that id |
    | `unknown-node` | the id | the served graph has none of that id |
    | `unknown-relation` | the name | the ontology has none of that name |
    | `unknown-revision` | the revision | a `Scheme` does not list it |
    | `trust-too-low` | the origin | a view with `trust` below `COMPUTED` |
    | `when-all` | the relation | `order`, `path` or `blocking` with `when=ALL` over conditional edges |
    | `view-mismatch` | the first field that differs | `node_state` with a view other than the stamp's |
    | `bad-path` | the path | `digest` given a repeated path or one outside its form |
    | `bad-text` | the path | `digest` given a text part that is not UTF-8 |
    | `bad-seq` | the number | evidence or a stamp with a `seq` out of range |
    | `bad-pairs` | the key | `pairs` given a key or a value that is not a string |
    | `source-overlap`, `source-missing` | the binding kind | two sources own a kind; no source owns one `guarded` needs |
    | `dest-not-empty` | the path | `checkout_tree` into a directory that holds something |
    | `scope-mismatch` | the key | `attest` on a context that names another workflow or stage |
    | `stage-open` | the first open step | `attest` with a step not `CLOSED` |
    | `stage-writes` | the pipeline's id | `attest` on a pipeline with several action steps, or with one that declares no `writes` |
    | `written-missing` | the stage | `attest` with no `Written` that matches its write, snapshot, scope and pipeline |
    | `written-unexpected` | the write | `attest` with a `Written` on a pipeline without an action step |
  - **Permutations.** The runner also builds each case with its declarations reversed and rotated,
    and the answers must be byte-identical.
- **Distribution** (D-ALATYR-PUBLISH): not published to a registry for now. A consumer pins a tag of
  the GitHub repository — for Python a direct reference
  (`alatyr @ git+https://github.com/<owner>/alatyr@v0.1.0`), for the twin the same tag. Publishing to
  PyPI and npm under `alatyr` is a later step, after checking the name is free on both.

## Plan

Each phase ends with its acceptance met; the first one already meets the trunk decision, and the
first four reach the first real consumer (D-ALATYR-PLAN-ORDER).

1. **Trunk — core and one pipeline.** `model`, `ontology`, `build`, `graph`, `order` and `cycles`,
   `evidence` (without stamps), `pipeline`, `pipeline.render`, `yamlsub`. A pre-commit pipeline
   declared in YAML. *Accept when:*
   - the pipeline renders to prose, its loop with its `on` requirement and its hand-off included;
   - `next_steps` and `check` answer from fake providers in tests;
   - `check` refuses a step whose chain lacks evidence and names that evidence, and a test fails when
     that check is removed;
   - in a chain `A → B → C`, stale evidence on `A` blocks `C` even though `B` has a fresh pass;
   - `may_write` for the pipeline's write:
     - is allowed with the whole chain closed, and only then: never while a check before the action
       step is `OPEN`;
     - is refused when the bound value changes after the review has passed, and stays allowed after
       a change that leaves it as it was (in git, a staged change moves `tree`, an unstaged one
       does not);
     - is refused for a write no step allows;
     - returns the bindings it was decided on;
   - observed evidence bound to an old binding value, or from another run or session, does not close
     a step, and observed evidence does not satisfy an independent requirement;
   - a requirement with `issuers` ignores records by anyone else;
   - a `repeats` name is not closed by a record of an earlier run, and an `OBSERVED` record does not
     close it when its requirement is `independent`;
   - two different records of one name with one `seq` raise `EvidenceConflict`, and a `seq` above
     2⁵³ − 1 is refused when read;
   - a pipeline call refuses a context whose scope lacks `run` or `session`;
   - a `fail` recorded after a `pass` at the same binding leaves the requirement unmet;
   - in a loop:
     - a failed review reopens the span at that binding;
     - a `pass` recorded after a failure at the same binding does not close the loop step;
     - two failing records at one value spend one round;
     - a step on a parallel branch between `back_to` and the loop step is not in the span;
     - failing attempts are counted per run, so failures in an earlier run use up no round, while a
       value that failed there stays spent, even with a later `pass` at it;
     - the failure that reaches the round limit returns a `Handoff` and offers no step of the span;
     - a `resume` bound to the value the loop exhausted at grants another `rounds` attempts, once
       however often it is recorded, and one bound to another value grants nothing;
     - the `Handoff` names that value;
     - after exhaustion, a `pass` at a new binding value closes no span step and `may_write` refuses,
       until a `resume`;
     - `back_to` is offered again only when its predecessors outside the span are `CLOSED`;
     - a failing record by an issuer `on` does not list spends no round, and a new session in the same
       run does not unspend a value;
   - an action step whose predecessors are `CLOSED` is `OPEN` to `check`, `next_steps` and `may_write`
     alike, and stays `OPEN` after its write as long as they stay `CLOSED`; a write that moves a value
     they bind to makes it `BLOCKED`;
   - `order` and `cycles` count a component's branches alike, and over the limit `order` raises
     `BranchLimitError` even when the branch it was asked for is acyclic;
   - an unknown source end and an unknown target end both become gaps, and a rejected declaration
     leaves none;
   - every date form of § [Determinism](#determinism) normalises, and `24:00:00`, a second `60`, a
     fraction, `2026-02-29` and a result outside years 0001 to 9999 are refused: `bad-date` in `build`,
     `DateError` for a view's `at`;
   - each compile error of § [Calls](#calls) except the `include` ones is rejected with its reason,
     `writes` on a step with `closes_by`, an explicit `closes_by: []` and `duplicate-requirement`
     included;
   - the import-isolation test passes: standard library and `alatyr` only, nothing from `alatyr`
     inside `alatyr/yamlsub/`, only the listed edges between domains, and outside a tool adapter only
     the allowlisted standard-library modules and none of the forbidden builtins; and
     `alatyr.yamlsub`, imported in a fresh interpreter, loads no `alatyr` module but the root package
     and its own;
   - the isolation test fails on `import io` with `io.open(...)`, on `import urllib.request as r` and
     on `from os import open as o` placed in a domain module;
   - an integer written `1.0`, `1e0`, `1.0000000000000001` or `-0` in a JSON fixture is refused, and a lone
     surrogate in a string passed to `build` directly raises `UnicodeInputError` with its path;
   - `alatyr.yamlsub` parses, types and emits the pipeline file and its own corpus, refuses what is
     outside the subset with the line, column and construct, and `parse(emit(v)).value == v` holds;
     an escaped surrogate pair reads as one code point, a lone surrogate is refused, columns
     count code points, and a line starting with `#` inside a block scalar stays text;
   - each form the YAML subset refuses is a corpus case, those of D-ALATYR-YAML-GRAMMAR included, and
     a sequence at its key's indent reads like a deeper one;
   - `emit` gives a value that reads back for `"  a\nb\n"`, `"\n"`, `"a\r\nb\n"`, `"a\x01\nb\n"`, `"a: b"`,
     `"- a"`, `"#a"` and `""`;
   - `rolle: author` and `rounds: two` in one pipeline file give one `CompileError` with both findings
     and their positions, and a syntax fault gives `SubsetError`;
   - each rejection of § [Building a graph](#building-a-graph) has a case: an unknown kind and relation,
     a reserved id, `node-conflict`, `edge-conflict`, an origin the relation refuses, an `INFERRED`
     support without a quote, an edge without a support, `proposed-unknown-node`, `no-known-end`, and
     `valid_from` not before `valid_to`;
   - each reason for which an ontology fails to load has a case;
   - `order` raises `CycleError` with the canonical cycle, lists a node with no edge of the relation, and
     lists no gap;
   - a requirement and a loop without a provider raise `ProviderMissing`;
   - each reason of an unmet requirement has a case, the mixed records of
     § [Evidence and derived state](#evidence-and-derived-state) included, and a context without the
     bound kind is `binding-missing`;
   - two pipelines that differ only in `id`, `title`, `role` and `instructions` share a digest, any
     difference in the compiled form changes it, and the corpus holds a reference digest;
   - every `CallRefused` reason a phase makes reachable has a case in that phase;
   - the case format, its references and its fakes run the cases of this phase.
2. **`binding`, its git adapter and the pipeline's `write_gate` adapter**
   (§ [Domains and adapters](#domains-and-adapters)).
   *Accept when*, in a temporary repository:
   - `GitSource` returns the staged tree, the head, their pair and the branch;
   - `check_index` refuses when the index, the head or the branch moved after the verdict;
   - `write_gate.write` refuses a write the pipeline does not allow and a write with no registered
     operation, each with its reason, and runs the operation registered under the write's name and
     no other;
   - `write_gate.write` refuses when any source of the snapshot moved between its snapshot and the
     write, not only the one the write touches;
   - a `fail` recorded after `gate` at unchanged bindings makes `write` refuse;
   - `commit` refuses when the branch moved;
   - a switch to another branch at the same commit after the snapshot makes `write_gate.write` refuse,
     and `commit` called directly never moves that other branch;
   - a requirement bound to `ref` is not met after a switch to another branch at the same commit;
   - `commit` and `check_index` refuse during an unfinished merge, cherry-pick or rebase and on a
     detached head, each with its state;
   - `commit` makes a commit whose tree and parent are the verdict's, and `Written.after` names it even
     when another commit lands before the sources are read again; that one shows in `observed` only;
   - `Written` carries the scope and the digest of the pipeline that allowed it;
   - `sources` given as a one-shot iterator works;
   - `checkout_tree` writes the staged content, not the unstaged edits of the working copy, and an
     unstaged `.gitattributes` does not change it;
   - in a repository with no commit, the adapter refuses with `unborn`;
   - with conflicts left by a merge, a cherry-pick, a rebase or a `git stash pop`, `write_gate.write`
     raises `GitStateError` with the state;
   - the cases of `write_gate` run from the corpus with fakes, the git adapter's in a temporary
     repository.
3. **Generated regions.** `alatyr.regions`: `Region`, `regions`, `replace`, `RegionError`
   (§ [Rendering and reports](#rendering-and-reports)). *Accept when:*
   - a marker that is unpaired, nested, repeated or not in `allowed` is an error with its code
     (`region-unpaired`, `region-nested`, `region-repeated`, `region-not-allowed`), and a required
     region the text lacks is `region-missing`;
   - a marker inside a four-backtick fence that holds a three-backtick line is text, a marker after
     an unclosed fence is text, and a line that only resembles a marker is text;
   - `replace` refuses a body with an unclosed fence or a marker line as `region-body`, and a
     non-empty body without a final `\n`; it accepts an empty body;
   - a document with `\r\n` line ends gives the same regions as with `\n`, `replace` keeps its line ends,
     and the bytes outside the region do not change;
   - with several faults, the one reported follows the order of § [Digest](#digest);
   - `region-missing` has `line` null and names the first missing id, in `regions` and in `replace`;
   - a fence and a marker inside a list item and inside a block quote are text, and an indented
     marker line is text;
   - a column-1 fence closed by a line indented 1 to 3 spaces is closed, and a region after it is found;
   - `pipeline.render` lands in a region by `replace`, and `regions` reads it back unchanged.
4. **The first host: its commit gate.** akmon's adapter: its pre-commit pipeline as alatyr data with
   its prose rendered into its pipeline document, and a commit path built on `write_gate` and
   `binding/adapters/git`. Tracked in akmon, not here. *Accept when*, in a test repository, a commit
   without a passing review, and a commit after the index or the head changed, are both refused, and a
   reviewed commit goes through with the reviewed tree and parent; a commit whose staged file is
   broken while the working copy holds the fix is refused, because its tests ran on the staged tree;
   a hand-edited generated region is the finding `region-stale`, and a deleted mandatory region is
   `region-missing`.
5. **Queries and reports.** `dangling`, `orphans`, `reach`, `path`, `neighbourhood`, `blocking`,
   `proposals`, `diff`; `report` text, JSON, card, dump, diff and the HTML explorer.
   *Accept when:*
   - each query has a case in the conformance corpus, including ties between shortest paths, a
     component with several cycles, conditional branches and unresolved edges;
   - the dump is byte-identical across permutations of the declarations, supports that differ only
     in `span` or `version` included, and matches the canonical JSON rules byte for byte;
   - `2026-01-01` and `2026-01-01T00:00:00Z` give one edge key;
   - `impact` and `provenance` follow `change` in both its values, and `blocking` passes over a
     relation with `gates: false`;
   - a call about a hidden node and one about a node that does not exist give the same refusal;
   - the dump lists nodes and then edges in the forms of § [JSON forms](#json-forms);
   - an alias `क` does not match inside `कि`;
   - `names_in` returns source offsets for a decomposed accent, and the leftmost-longest match for
     overlapping aliases;
   - conjoining Hangul jamo match the precomposed alias in `build` and `names_in` alike;
   - a component over the branch limit is a `too-many-branches` error that fails an `acyclic`
     relation, and the branch count of six keys with one named value each is 64;
   - no query answer, `proposals`, `diff`, card, dump or explorer passes through or names a node or
     edge its view hides (scope, validity, trust), and a call without a view serves only the public
     scope at `SOURCE`;
   - an edge between two aliases resolves and is checked on its resolved kinds, and an edge whose
     alias end resolves to a kind the relation does not allow is rejected and creates no gap;
   - a gap is served exactly when its unresolved edge and that edge's known end are;
   - an orphan rule's `trust` raises the view's threshold and never lowers it;
   - the registry resolves exact aliases and leaves an unknown name a gap; an alias of two entities,
     precomposed for one and decomposed for the other, raises `CompileError` in `build` and `names_in`;
     edges to two aliases of one entity with no declared node merge into one edge to one gap;
   - `dangling` serves an `INFERRED` citation of a missing decision at `trust=INFERRED` and not at the
     default;
   - an edge key in the dump and in a finding's `subject` is an array;
   - the explorer opens offline from one file, and a label holding `</script>` shows as text.
6. **Stamps and derived states.** `digest`, `Stamp`, `basis`, `node_state`. *Accept when:*
   - the corpus holds reference digests;
   - a node and a material of one name keep their own digests, a missing node digest raises
     `DigestMissing`, and a missing neighbour digest is `basis-changed`;
   - a change to a predecessor, or its replacement by a node with an equal digest, moves a stamped node
     to `basis-changed`;
   - a change inside an allowed generated region moves nothing;
   - a line that only resembles a marker, an indented one included, stays in the digest;
   - a text part without the `regions` flag that holds an unpaired marker line has a digest;
   - two different stamps of one node with one `seq` raise `EvidenceConflict`;
   - a citation that starts to dangle moves the node to `basis-changed`;
   - a stamp built with `basis` under one view reads `verified` under that view and is refused under
     another, and a parallel edge to a neighbour changes nothing.
7. **Composition and versioning.** `include`, `attest`, the `workflow` domain with its `write_gate`
   adapter, and the `versioning` domain.
   *Accept when:*
   - an included fragment expands with prefixed ids and wires its entry and exit steps;
   - an unknown fragment, an include cycle and an include depth over 8 are refused;
   - of two instances of one fragment with different `binds`, a record for one closes only that one,
     and two instances with the same effective map are refused, `content: content` counting as none;
   - two instances that both leave `config` unmapped share the evidence bound to it;
   - a stage stays `BLOCKED` without its upstream attestation and opens with it;
   - a stage stays `BLOCKED` when an upstream stage's attestation holds but that stage's own upstream
     does not, and `workflow.may_write` refuses a write in it;
   - an attestation of another pipeline, another digest, another stage or an issuer not in
     `attested_by` does not close a stage;
   - `attest` refuses a stage with an open step, and a stage with an action step but no matching
     `Written`, one of another stage or pipeline with the same write name and snapshot included; a
     stage without an action step attests with `after` equal to `before`;
   - compile errors: a stage whose pipeline has two action steps, or an action step without `writes`; a
     stage without `binds`, a root that only reads included; two stages with different `binds`; a check
     beside the action step; a writing stage parallel to another stage;
   - an attestation of `ci` at the commit `release` made, or at a foreign one, changes no stage's state;
   - `develop` asked to write after `ci` consumed its attestation is refused with `handed-on`, and each
     other workflow reason has a case;
   - after a stage's write, the next stage binds to the value the write produced (the new commit);
   - each row of the table in § [The `workflow` domain](#the-workflow-domain) holds for the example: a
     fix by `develop` after a failed CI is allowed, and `release` is refused on a commit made outside
     the workflow, before its first write and after it;
   - two workflows with a stage of one name, one pipeline, one run and one binding share neither
     evidence nor attestations;
   - an attestation of an earlier run closes no stage, so a second delivery starts with `develop`
     `OPEN`;
   - an `OBSERVED` `pass` recorded in one stage does not close a requirement of another stage with the
     same run, session and binding, and a `repeats` name is not closed by a record of another stage;
   - a one-step inline pipeline works as a stage, and its id is `<workflow>/<stage>`;
   - a hidden edition appears in no answer of `history`, `current` or `as_of`;
   - `current` and `as_of` follow the consumer's revision order, and a fork is a finding that
     `history` and `as_of` return and `current` raises;
   - `as_of` keeps an edge to a superseded edition with both its ends and drops editions after the
     revision with their edges;
   - the workflow's `write_gate` refuses a write in a stage that is not writable.
8. **The first host: its traceability.** akmon's traceability ontology and extractors, and the
   findings of the queries in its check command. Tracked in akmon, not here. *Accept when* a dangling
   citation in the prose of its specifications is a finding of its check command, named with its
   location.
9. **The JavaScript twin**, passing the whole corpus, permutations included. Usage adapters are
   part of the corpus; tool adapters are per language and are not.
10. **azvedi** adopts the core for its study plan with its own ontology (`unit`, `requires`,
   `recommends`, `study_gap`; an unresolved reference stays the built-in `gap`). What it needs from
   the core and does not find is a change here, with a corpus case. *Accept when* its study order and blocking path come from alatyr
   queries.

## Not in scope

- An execution loop, parallelism, retries or a durable store: they belong to a runner or an
  orchestrator that asks alatyr.
- Any model call.
- Parsing a consumer's documents: extractors are the consumer's.
- Writing a consumer's files, including the dump and generated regions: the consumer does it.
- A security boundary inside the host's process (D-ALATYR-WRITE-DISPATCH). `write_gate` keeps an
  honest host from writing on an unchecked or moved state; the host's own code chooses the gate and
  the operations, and a host that runs a workflow writes in a stage through the workflow's `write`.
- A consumer's business logic: it is built over the core, in the consumer
  (§ [Appendix: use cases](#appendix-use-cases-over-the-core)).

## Rejected alternatives

- **A graph in code (an agent-graph or workflow framework) as the source of a pipeline.** A model in a
  chat cannot read it, it cannot render prose, and a node that calls a model API itself bypasses the
  host's hooks. An orchestrator may convert an alatyr pipeline into such a framework; the pipeline stays
  alatyr data.
- **A stored graph or a state store.** It would be a second source of truth beside the artifacts. The
  graph is rebuilt from declarations; state is derived from evidence each time.
- **A general graph library as a dependency.** It brings no evidence, no ontology and no gate, and it
  breaks the stdlib-only rule; a few indexed dicts carry what alatyr needs.
- **A status field an agent writes.** A record an agent writes about its own work adds no trust;
  every state is derived.
- **`graphlib.TopologicalSorter` for order.** Its order depends on insertion, so the twin could not
  match it; Kahn's algorithm with the smallest id first is a few lines.
- **Enumerating every elementary cycle.** Their number grows exponentially; a component plus one
  canonical cycle names the fix just as well.
- **Binding a gating requirement to a value the write creates.** That value does not exist when the
  requirement is checked (§ [A.1](#a1-a-pre-commit-pipeline)).
- **Chaining evidence by hashing predecessors' evidence into each record.** It would put graph work on
  every evidence producer; the evaluator walks the chain instead (D-ALATYR-CLOSED).
- **A pipeline as a step of another pipeline.** It hides a stage boundary inside a node, where the
  kind of evidence changes; a workflow edge makes the boundary explicit. A similar nested construct,
  Airflow's SubDAG, was deprecated and then removed in favour of grouping and cross-DAG
  dependencies.
- **Top-level `<domain>_adapters` packages.** A domain and its adapters would live apart; nested
  `<domain>/adapters/` keeps a domain in one folder, and the I/O rule is a path rule either way.
- **Adapters named after a consumer product** (`akmon`, `azvedi`). A usage model outlives its first
  user and serves the next one unchanged.
- **Turning a `PROPOSED` edge's unknown end into a gap.** It would create a node from model output.

## Appendix: use cases over the core

Each use case here is built over the abstract core (D-ALATYR-LAYERS). The core knows none of them.
A.1 uses a domain adapter that ships with alatyr, and A.2 is a consumer's own business logic. They are
here so the engine is shaped for real uses.

### A.1 A pre-commit pipeline

akmon, the first host, declares its pre-commit pipeline as alatyr data (D-ENGINE-TRUNK). The binding
kinds `tree` and `change` get their meaning from `binding/adapters/git`: the hash of the staged index,
and the pair of the head commit and that hash.

```yaml
id: pre-commit
title: Pre-commit
steps:
  - id: tests
    role: engineer
    instructions: |
      Run the project's test runner. Fix failures before going on.
    closes_by:
      - {name: tests, kind: observed, binds: tree, outcome: pass}
  - id: checks
    role: engineer
    after: [tests]
    instructions: |
      Run the project's declared checks.
    closes_by:
      - {name: checks, kind: observed, binds: tree, outcome: pass}
  - id: review
    role: review
    after: [checks]
    instructions: |
      Review the staged diff in a fresh context. Each finding carries its grounds.
    closes_by:
      - {name: review-verdict, kind: independent, binds: change, outcome: pass}
    loop:
      back_to: tests
      rounds: 2
      on_exhausted: owner
  - id: commit
    role: owner
    after: [review]
    instructions: |
      Commit the reviewed tree.
    writes: [git.commit]
```

- **Why the review binds to `change` and not to the commit it gates** (D-ALATYR-WRITE-BINDING,
  D-ALATYR-WRITE-OP). The commit does not exist while the review is asked for; the staged index over
  the current head does. Binding to the new commit would never open the step, and binding to the head
  alone would let an unreviewed index through. The tests and checks run on the tree alone, so they
  bind to `tree`; the review reads a diff, so it binds to `change`, the head and the tree together.
- **The write** (D-ALATYR-SNAPSHOT, D-ALATYR-WRITE-OP, D-ALATYR-WRITE-DISPATCH). akmon's runner
  calls `write_gate.write` with its pipeline, its providers, a `GitSource` and a closure over
  `binding.adapters.git.commit` and the message registered under `git.commit`, so the snapshot, `may_write` and the
  write come from one call. Its tests run in a directory `checkout_tree` filled with the staged tree
  (D-ALATYR-INDEX-RUN). The commit is made on exactly the verified parent and tree, and compare-and-swap refuses
  it if the branch moved; the returned `Written` carries the new commit. A `pre-commit` hook inside
  `git commit` can only call `binding.adapters.git.check_index`, a preliminary check with a window
  before git's own write. All of this is generic; only the pipeline file and the providers are
  akmon's.
- **A run is one commit** (D-ALATYR-RUN-UNIT). akmon starts a run when work on a commit begins and keeps
  it through every failed review, until the commit lands. It does not start one for each hook call.
- **A learning label** — "self-check green, CI red" — is akmon's. The stage that re-checked writes it;
  alatyr supplies the two verdicts it compares.

### A.2 Traceability

This section states what the first host (akmon) builds on alatyr. It lives in the host's adapter, not
in alatyr, and is here so the core is shaped for it.

- **Ontology:** kinds `specification`, `requirement`, `scenario`, `decision`, `design`, `test`,
  `code`, `measurement`. Relations:

  | Relation | Joins | `change` | Notes |
  |---|---|---|---|
  | `approved_by` | specification → decision | backward | |
  | `has` | specification → requirement, requirement → scenario | forward | as `pairs` |
  | `covered_by` | scenario → test | forward | |
  | `cites` | `any` → decision, measurement | backward | |
  | `implements` | code → requirement | backward | |
  | `refines` | design → decision | backward | |
  | `modifies` | requirement → requirement in another specification | forward | acyclic |
- **Extractors** read what the host already parses — requirement and scenario ids, `Test:` lines,
  decision-block ids, measurement ids — plus the explicit approval header the host adds to a
  specification (D-ENGINE-IDS), and prose citations of decisions and measurements.
- **Findings** the host gates on:
  - dangling citations;
  - scenarios without a resolved test;
  - tests no scenario names;
  - decisions nothing cites;
  - cycles in `modifies`;
  - specifications in `basis-changed`.

  Citations in prose are `INFERRED`, below the default view, so the host asks twice with
  `View(trust=INFERRED)`:
  - `orphans`, where the rule "a decision is cited" then counts them. Every other orphan rule sets
    `trust: source`;
  - `dangling`, of which it keeps the `cites` edges, so a citation of a missing decision fails the
    gate (D-ALATYR-CITE-TRUST).

  Every other finding, `dangling` over the other relations included, reads at the default `SOURCE`.
- **Queries an agent asks** instead of searching: the provenance of a specification, the impact of a
  change to a decision or a function, the card of a node — its neighbours by relation with one
  evidence line each. A card costs a few hundred tokens where a search costs several reads.
- **Coverage is existence, not proof.** A `covered_by` edge says a scenario names a test, and an
  unresolved one says nothing. That the test asserts the scenario is evidence of another kind — an
  observed run, a review — and stays a separate step.
