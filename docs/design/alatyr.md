# alatyr — a graph of declared links, judged by evidence

**Status:** Draft for review. Every choice under [§ Decided](#decided) was made by the owner; no
choice is open.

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
10. [Traceability — the first host's use](#traceability--the-first-hosts-use)
11. [Rendering and reports](#rendering-and-reports)
12. [The data format](#the-data-format)
13. [Packaging](#packaging)
14. [Plan](#plan)
15. [Not in scope](#not-in-scope)
16. [Rejected alternatives](#rejected-alternatives)

## What it is

A **standard-library-only** Python package (a JavaScript twin follows) that:

- **declares a graph as data** — typed nodes, typed edges, and an *ontology* that says which kinds a
  relation may join and which origins it accepts;
- **checks it** — dangling references, orphans, cycles where a relation must be acyclic, edges a
  relation does not allow;
- **answers questions over it** — order, reachability forward (impact) and backward (provenance),
  the neighbourhood of a node as a card;
- **judges state from evidence** — a node is closed, open, blocked, or changed since review, derived
  from evidence bound to a content digest or a commit, never from a status someone typed;
- **declares a pipeline as data** — steps, roles, instructions, predecessors, bounded loops, the
  evidence that closes a step and the outward writes it allows — and answers *check*, *next*, *tree*
  and *render* over it;
- **renders** prose, reports, node cards and stable dumps from the same data, so a rule lives once.

alatyr **runs nothing**, does **no I/O of its own**, makes **no model call** and **keeps no state**. The
caller passes declarations, evidence providers and the run's context; alatyr returns typed answers.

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
| D-ENGINE-TRUNK (b) | The first result is the core plus one pipeline — a pre-commit pipeline as data, rendered to prose, with `check` and `next` answering from fake providers. |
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
| akmon (the first host) — pipelines | steps | `after`, a bounded loop | `check` before a step or an outward write; `next`; `tree`; `render` |
| akmon — traceability | requirement, scenario, decision block, design, specification, test, code symbol, measurement | `approved_by`, `covered_by`, `cites`, `implements`, `refines`, `modifies` | dangling, orphans, cycles; impact of a change; provenance of a specification; a node card for an agent |
| azvedi — the study plan | study unit, gap | `requires` (hard, soft, conditional on a goal, role or branch) | order by prerequisites per track; blocking path; changed-after-review and evidence-changed |
| Potential — a knowledge graph over an azvedi consumer's material (e.g. `exam_preparing`), served through MCP | study unit, concept, term, source, gap | relations declared by an ontology, with origin and a quote per inferred edge | neighbourhood and node card; path between two nodes; diff between two builds; edges a model proposed, kept apart until acknowledged |

What the knowledge-graph use brings into the core: the ontology as data validated at load, the origin
lattice with a quote required on an inferred edge, gap nodes instead of dropped references, one edge
merged from many sources, byte-stable dumps, the node card and the diff of two builds.

```
             ┌──────────────── a consumer ────────────────┐
             │ ontology (YAML)   extractors   providers   │
             └──────┬───────────────┬────────────┬────────┘
                    ▼               ▼            ▼
alatyr:   ontology ─► build ─► graph ─► query / state ─► report / render
                                 ▲
                         pipeline (schema → graph, check/next/tree/render)
```

## Architecture

One package, `alatyr`, with modules that import only downward:

| Module | Owns | Imports |
|---|---|---|
| `alatyr.model` | frozen value types: `Node`, `Edge`, `Support`, `Origin`, `Finding` | — |
| `alatyr.ontology` | `Ontology`, `Kind`, `Relation`, `OrphanRule`; loading and validation | `model` |
| `alatyr.build` | `build(declarations, ontology) -> Build`: graph plus rejections | `model`, `ontology` |
| `alatyr.graph` | `Graph`: an immutable indexed graph (adjacency both ways, per relation) | `model` |
| `alatyr.query` | order, cycles, dangling, orphans, reach, path, neighbourhood | `graph`, `ontology` |
| `alatyr.evidence` | `Evidence`, `Binding`, `Provider`, `RunContext`, `Stamp`, digest function, derived states | `model`, `graph` |
| `alatyr.pipeline` | pipeline schema, compile to graph, `check`, `may_write`, `next`, `tree`, `render` | all of the above |
| `alatyr.report` | text and JSON for findings, the node card, the stable dump, diff of two builds, HTML explorer | `model`, `graph`, `query` |
| `alatyr.yamlsub` | a **subpackage** (`alatyr/yamlsub/`): the YAML-subset reader and writer and field typing (§ [The data format](#the-data-format)) | standard library only — nothing from `alatyr` |

- **Isolation is tested** in two directions: a test walks every module's imports with `ast` and fails
  on anything outside the standard library and `alatyr` itself, and fails on any import of `alatyr`
  from inside `alatyr/yamlsub/`. The core reaches the subpackage only through its loading functions
  (`ontology.load`, `pipeline.load`); every other core function takes already-parsed mappings.
- **The core is the graph, its checks and its states;** `pipeline` is the first schema built on it.
  If a second schema module ever needs its own release cadence, `pipeline` can leave for its own
  package without a change to the core, because it imports only the core.
- Every public callable reads `f(subject, *rest)`: the graph, pipeline or node it acts on first, then
  what to do.

## Data model

All value types are `@dataclass(frozen=True)`. A graph is built once and never mutated; a changed
declaration means a new build.

```python
class Origin(enum.IntEnum):          # strongest last, so `origin >= trust` filters
    PROPOSED = 0     # a model proposed it; not acknowledged
    COMPUTED = 1     # a statistic or a derivation; claims no meaning
    INFERRED = 2     # read from prose; every support carries a quote
    SOURCE = 3       # read from a structured field of the material
    AUTHOR = 4       # declared by a person, or acknowledged by one

@dataclass(frozen=True)
class Node:
    id: str                      # from the material or a registry, never from model output
    kind: str
    label: str = ""
    attrs: Mapping[str, str] = field(default_factory=dict)

@dataclass(frozen=True)
class Support:
    where: str                   # a location: path, path#anchor, path::symbol
    quote: str = ""              # required when the edge is INFERRED
    digest: str = ""             # digest of the supporting material when it was read

@dataclass(frozen=True)
class Edge:
    relation: str
    source: str
    target: str
    origin: Origin
    supports: tuple[Support, ...]
    condition: Mapping[str, str] = field(default_factory=dict)   # e.g. {"goal": "exam"}
```

- **An edge's key is `(relation, source, target, condition)`.** Two declarations of the same edge
  merge into one: the strongest origin wins and the supports join. One claim, many sources.
- **A gap node.** A reference that resolves to no node becomes a node of kind `gap` with id
  `gap/<reference>` instead of being dropped; a dangling reference is then an ordinary query result,
  and the graph still shows where it pointed.
- **No model output in a key.** An id comes from the material, a registry, or a manifest. A model may
  propose an edge (`PROPOSED`); it never names a node.
- **Trust is a query parameter, not a property of the graph.** Order, cycles and gates read edges at
  `origin >= SOURCE` by default; a `PROPOSED` edge is listed as a proposal and joins nothing until a
  person acknowledges it, which the consumer records as `AUTHOR`.

### The ontology

The ontology is data the consumer owns, validated at load.

```yaml
kinds:
  step: {}
  requirement: {}
  test: {}
relations:
  after:
    from: [step]
    to: [step]
    acyclic: true
    origins: [author]
  covered_by:
    from: [requirement]
    to: [test]
    origins: [author, source]
orphans:
  - kind: test
    needs: {incoming: covered_by}
    severity: warning
```

- `acyclic: true` makes a cycle in that relation a finding; it is checked per condition branch, after
  conditional edges that do not apply are filtered, so a cycle in another branch blocks nothing.
- `origins` lists the origins a relation accepts; an edge outside them is a rejection.
- `orphans` lists, per kind, which relation a node must have; a node without it is an orphan finding.
  Orphan rules are data because "orphan" means something different per kind.
- An ontology that names an unknown kind or has no `from`/`to` fails to load, with the reason.

## Building a graph

```python
def build(declarations: Iterable[Declaration], ontology: Ontology) -> Build: ...

@dataclass(frozen=True)
class Build:
    graph: Graph
    rejections: tuple[Finding, ...]
```

- A `Declaration` is a node or an edge as the consumer's extractor emits it, with its supports.
- Build **rejects with a reason**, never silently: an unknown kind or relation, an origin the relation
  does not accept, an edge joining kinds the relation does not allow, an `INFERRED` edge with a
  support without a quote. A rejected declaration is not in the graph; the rejection says why.
- A reference to an unknown node becomes a gap node; the edge is kept.
- The graph is **not committed** by a consumer as a source of truth. It is rebuilt in memory from the
  declarations; the stable dump (§ [Rendering and reports](#rendering-and-reports)) is a review
  surface and may be cached.

## Queries

Every query takes the graph first and returns typed results. `trust` defaults to `Origin.SOURCE`;
`when` selects a condition branch.

| Query | Answer |
|---|---|
| `order(graph, relation, *, when, trust)` | a topological order (`graphlib.TopologicalSorter`); raises `CycleError` naming the cycle |
| `cycles(graph, *, when, trust)` | each cycle in each `acyclic` relation, as a node path |
| `dangling(graph)` | gap nodes with the edges that point to them and their supports |
| `orphans(graph, ontology)` | nodes that break an orphan rule |
| `reach(graph, node, *, relations, direction, depth, trust)` | the nodes reachable forward (impact) or backward (provenance), with the path to each |
| `path(graph, source, target, *, relations, trust)` | the shortest path, or none |
| `neighbourhood(graph, node, *, relations, depth)` | neighbours grouped by relation and direction, with supports — the data of a node card |
| `blocking(graph, node, relation, *, satisfied)` | for a node that cannot be reached, the path of unsatisfied predecessors that blocks it |
| `diff(old, new)` | nodes and edges added, removed and changed between two builds |

- **Impact** is `reach(..., direction="forward")` over the relations a consumer marks as carrying a
  change; **provenance** is the same backward. For a specification: backward over `approved_by` gives
  the decisions that approve it, forward over `covered_by` the tests to re-run.
- A query never fails on a gap node; it reports it.

## Evidence and derived state

A node's state is derived, never typed. alatyr reads evidence through providers the caller passes in
and binds it to what it was about.

```python
@dataclass(frozen=True)
class Binding:
    kind: str        # "tree" | "commit" | "digest" | a consumer's own kind
    value: str

@dataclass(frozen=True)
class Evidence:
    name: str                    # the evidence a step or node declares, e.g. "tests"
    kind: EvidenceKind           # OBSERVED | INDEPENDENT
    binding: Binding
    outcome: str                 # "pass" | "fail" | a consumer's own value
    by: str                      # who produced it: the run itself, CI, another stage's account
    where: str = ""              # a location for a person to inspect

@dataclass(frozen=True)
class RunContext:
    bindings: Mapping[str, str]  # the current values: {"tree": "<hash>", "commit": "<sha>"}
    session: str                 # the run's session id; scopes OBSERVED evidence

class Provider(Protocol):
    def read(self, name: str, context: RunContext) -> tuple[Evidence, ...]: ...
```

- **No evidence is a valid answer**, an empty tuple. A provider that cannot read its source raises;
  alatyr does not turn a failure into "missing".
- **Two kinds of evidence:**
  - `OBSERVED` — what the run itself saw, such as the tests a hook watched and their exit code. It
    orders the run's own steps only. It is valid while its binding equals the context's current value
    (an edit after the tests changes the tree hash and voids it) and only within its session.
  - `INDEPENDENT` — a check made by another party: CI at the head commit, a verdict from another
    stage's account. A gate **between** stages reads only this kind.
- **A requirement says what closes it:** `{name, kind, binds: tree|commit|…, outcome: pass}`. Evidence
  of another kind, another binding value or another outcome does not close it, and the answer says
  which of the three failed.
- **Digest.** `digest(parts)` is sha256 over canonical bytes the caller passes: each part framed by
  its path and length, text normalised to NFC and LF, generated regions removed
  (§ [Rendering and reports](#rendering-and-reports)). alatyr reads no file; the caller hands it bytes.
  The digest carries a generation prefix (`d1:`) so a change in canonicalisation is visible.
- **Stamp and derived states.** A `Stamp(node, digest, basis, by, report)` records that a node was
  reviewed at a digest, with `basis` the digests of its predecessors in a named relation at that
  moment. Stamps are inputs the consumer stores; alatyr derives from them:

  | State | When |
  |---|---|
  | `verified` | a stamp exists, its digest equals the node's digest, and its basis is unchanged |
  | `changed-after-review` | the node's digest differs from the stamp's |
  | `basis-changed` | a predecessor's digest differs from the stamp's basis — e.g. a decision that approves a specification changed after the specification was accepted |
  | `evidence-changed` | a bound support's digest changed |
  | `draft` | no stamp |

  Only the consumer's tool writes a stamp, and only after an independent review; nobody writes a
  state.
- **A learning label** — "self-check green, CI red" — is not alatyr's. The stage that re-checked writes
  it; alatyr supplies the two verdicts it compares.

## The pipeline module

A pipeline is data; alatyr compiles it to a graph of `step` nodes joined by `after`, and answers over it.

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
      Review the diff in a fresh context. Each finding carries its grounds.
    closes_by:
      - {name: review-verdict, kind: independent, binds: commit, outcome: pass}
    loop: {back_to: tests, rounds: 2, on_exhausted: {role: owner}}
  - id: commit
    role: owner
    after: [review]
    instructions: |
      Stage and commit.
    writes: [git.commit]
```

**A step** has an `id`, a `role`, `instructions` (markdown), `after` (its predecessors), `closes_by`
(the evidence that closes it), optional `writes` (the outward writes it allows), an optional `loop`,
and optional `repeats` (checks a later stage runs again or reads from an independent party instead of
trusting the earlier stage's self-check).

**A bounded loop** is a back edge from the step to `back_to`, outside the acyclic check. The round
number is counted from evidence: the number of distinct bindings at which the loop step's closing
evidence was recorded with a failing outcome. When it reaches `rounds`, the step is `exhausted` and
`next` returns the `on_exhausted` hand-off instead of another round.

**Calls:**

```python
def check(pipeline: Pipeline, step: str, providers: Mapping[str, Provider], context: RunContext) -> Verdict: ...
def may_write(pipeline: Pipeline, write: str, providers: ..., context: RunContext) -> Verdict: ...
def next_steps(pipeline: Pipeline, providers: ..., context: RunContext) -> tuple[Open, ...]: ...
def tree(pipeline: Pipeline, providers: ..., context: RunContext) -> tuple[Verdict, ...]: ...
def render(pipeline: Pipeline) -> str: ...

class StepState(enum.Enum):
    CLOSED = "closed"        # its own evidence is present and valid
    OPEN = "open"            # predecessors closed, own evidence missing
    BLOCKED = "blocked"      # a predecessor is not closed
    EXHAUSTED = "exhausted"  # its loop used every round

@dataclass(frozen=True)
class Missing:
    step: str
    evidence: str
    kind: EvidenceKind
    reason: str              # "absent" | "stale-binding" | "wrong-kind" | "outcome"

@dataclass(frozen=True)
class Verdict:
    step: str
    state: StepState
    missing: tuple[Missing, ...]     # what keeps it from closing, or its predecessors from closing

@dataclass(frozen=True)
class Open:
    step: str
    role: str
    instructions: str
```

- `check` refuses a step whose predecessor lacks evidence and **names** that evidence: step, name,
  kind and reason.
- `may_write` finds the step that allows the write and answers as `check` on it; a write no step
  allows is refused. A host's hook asks this before an outward write.
- `next_steps` returns every `OPEN` step — several when branches run side by side.
- Under supervision an agent asks `next_steps` and the hook asks `check`; only outward writes are hard
  gates. An unattended runner picks the next step itself from `next_steps`, so a run cannot skip one,
  and re-asks alatyr after each step instead of trusting its own record.
- A pipeline that fails to compile — an unknown predecessor, a cycle outside a loop, a `writes` value
  two steps claim, a loop whose `back_to` is not upstream — is rejected with the reason.

## Traceability — the first host's use

This section states what the first host (akmon) builds on alatyr. It lives in the host's adapter, not
in alatyr, and is here so the core is shaped for it.

- **Ontology:** kinds `specification`, `requirement`, `scenario`, `decision`, `design`, `test`,
  `code`, `measurement`; relations `approved_by` (specification → decision), `has` (specification →
  requirement → scenario), `covered_by` (scenario → test), `cites` (any → decision, measurement),
  `implements` (code → requirement), `refines` (design → decision), `modifies` (requirement →
  requirement in another specification, acyclic).
- **Extractors** read what the host already parses — requirement and scenario ids, `Test:` lines,
  decision-block ids, measurement ids — plus the explicit approval header the host adds to a
  specification (D-ENGINE-IDS), and prose citations of decisions and measurements.
- **Findings** the host gates on: dangling citations, scenarios without a test, tests no scenario
  names, decisions nothing cites, cycles in `modifies`, specifications in `basis-changed`.
- **Queries an agent asks** instead of searching: the provenance of a specification, the impact of a
  change to a decision or a function, the card of a node — its neighbours by relation with one
  evidence line each. A card costs a few hundred tokens where a search costs several reads.
- **Coverage is existence, not proof.** A `covered_by` edge says a scenario names a test. That the test
  asserts the scenario is evidence of another kind — an observed run, a review — and stays a separate
  step.

## Rendering and reports

| Form | Function | Notes |
|---|---|---|
| Pipeline prose | `pipeline.render(pipeline)` | headings per step, role, predecessors, the evidence that closes it, the writes it allows, then its instructions verbatim |
| Findings | `report.text(findings)`, `report.json(findings)` | sorted, stable, one line per finding with its location |
| Node card | `report.card(graph, node, *, relations, depth)` | neighbours grouped by relation and direction, one support per neighbour |
| Stable dump | `report.dump(graph)` | jsonl, keys and records sorted, byte-identical for an identical graph; `save` writes nothing when the bytes are unchanged |
| Diff | `report.diff(old, new)` | what a change added, removed or re-pointed |
| Explorer | `report.html(graph)` | one self-contained file, the graph as embedded JSON and inline script, no network |

**Generated regions.** A render lands in a host's document between markers:

```markdown
<!-- alatyr:begin pipeline/pre-commit -->
… generated …
<!-- alatyr:end pipeline/pre-commit -->
```

- alatyr provides `regions(text) -> tuple[Region, ...]` and `replace(text, region_id, body) -> str`; the
  host reads and writes the file.
- The digest of a document excludes its generated regions, so regenerating a region does not move a
  reviewed document to `changed-after-review`.
- The host's check compares each region with a fresh render; a difference is a finding.

## The data format

Declarations are YAML (D-ENGINE-FORMAT). The standard library has no YAML reader, and a dependency
would break the stdlib-only rule.

**A strict subset with alatyr's own loader, `alatyr.yamlsub`** (D-ALATYR-YAML (a)).

- **What the subset holds:** block mappings, block sequences, flow sequences and flow mappings of
  scalars, the literal `|` and folded `>` block scalars, plain, single- and double-quoted scalars,
  comments.
- **What it refuses:** anchors, aliases, tags, multiple documents, merge keys, complex keys. A file
  outside the subset fails with its line and the construct.
- **Every scalar is read as a string, numbers included.** The loader does not guess types: `rounds: 2`
  is read as `"2"`, `enabled: no` as `"no"`, `version: 1.10` as `"1.10"`. **The schema types a field**:
  the pipeline schema declares `rounds` an integer, so `"2"` becomes `2`, and `rounds: two` fails with
  the line, the field and the expected type. A field the schema declares a string keeps `"1.10"` as
  written — it never becomes the float `1.1`, and `no` never becomes `False`. A person writes numbers
  plainly, without quotes; quoting changes nothing.
- **Booleans** are typed the same way: a field declared boolean accepts `true` and `false` only.
- Every file in the subset is valid YAML, so an editor and a full YAML parser read its structure the
  same way; a development-only test parses the corpus with a full parser and compares the structure.
- The JavaScript twin implements the same subset and the same typing against the same corpus.

Rejected: a YAML library as a dependency (the package would no longer be stdlib-only, the scalar
typing would be the library's, and the twin would need another library with other edge cases); an
optional extra that uses a full library when installed (two readings of one file — what the
conformance corpus exists to prevent).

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
def parse(text: str, source: str = "<string>") -> Value: ...       # Value = str | list[Value] | dict[str, Value]
def emit(value: Value) -> str: ...                                  # canonical subset text
def typed(value: Value, field: Field, where: str) -> object: ...    # a scalar or a nested shape to its declared type

@dataclass(frozen=True)
class Field:
    kind: str            # "str" | "int" | "float" | "bool" | "list" | "map"
    item: Field | None = None
    required: bool = True

class SubsetError(ValueError):
    source: str
    line: int
    column: int
    construct: str       # what was refused or expected, e.g. "anchor", "tab indentation", "int"
```

- **`parse`** returns plain strings, lists and dicts with keys in file order; it does no typing.
- **`emit`** writes the canonical form: two-space indentation, keys in the given order, a block scalar
  `|` for multi-line strings, quotes only where a plain scalar would not read back as the same string.
  `parse(emit(v)) == v` holds for every value in the corpus; `emit` is what a consumer uses to write a
  stamp or a generated file.
- **`typed`** converts by the declared field: `"2"` to `2` for `int`, `"true"`/`"false"` only for
  `bool`, and raises `SubsetError` naming the source, line, field and expected type otherwise.
- **Positions travel with values** in an error: `parse` records a line for every node, so a typing
  error found later still names the line in the file.
- The subpackage keeps its own conformance cases (`conformance/yamlsub/`): text in, parsed value out,
  and the refusals with their line and construct. The JavaScript twin has the same subpackage and
  passes the same cases.
- The core takes already-parsed mappings, so a consumer that parses another way can still call it.

## Packaging

- `pyproject.toml` with `dependencies = []`; development tools (pytest, ruff, a type checker) in a
  development group only.
- **The Python floor is 3.11** (D-ALATYR-PYFLOOR): no syntax and no standard-library API newer than
  it.
- The public surface is `alatyr.__all__` plus the module-level functions above; anything with a leading
  underscore is private.
- Versioning is semver from `0.1.0`; the minor version moves on any change of the public surface while
  `0.x`.
- **The JavaScript twin** (second pass) is an ES module package with no runtime dependency, the same
  module split and the same answers. **One conformance corpus** binds the two:
  `conformance/<case>/` holds the declarations (YAML), the ontology, provider fixtures (evidence as
  JSON) and the expected answers (JSON). Both implementations run every case; a case one of them fails
  is a defect, never a documented difference.
- **Distribution** (D-ALATYR-PUBLISH): not published to a registry for now. A consumer pins a tag of
  the GitHub repository — for Python a direct reference
  (`alatyr @ git+https://github.com/<owner>/alatyr@v0.1.0`), for the twin the same tag. Publishing to
  PyPI and npm under `alatyr` is a later step, after checking the name is free on both.

## Plan

Each phase ends with its acceptance met; the first one already meets the trunk decision.

1. **Trunk — core and one pipeline.** `model`, `ontology`, `build`, `graph`, `order` and `cycles`,
   `evidence`, `pipeline`, `pipeline.render`, `yamlsub`. A pre-commit pipeline declared in YAML.
   *Accept when:*
   - the pipeline renders to prose;
   - `next_steps` and `check` answer from fake providers in tests;
   - `check` refuses a step whose predecessor lacks evidence and names that evidence, and a test fails
     when that check is removed;
   - observed evidence bound to an old tree hash does not close a step; observed evidence does not
     satisfy an independent requirement;
   - a loop stops at its round limit and hands off;
   - the import-isolation test passes: standard library and `alatyr` only, and nothing from `alatyr`
     inside `alatyr/yamlsub/`;
   - `alatyr.yamlsub` parses, types and emits the pipeline file and its own corpus, refuses what is
     outside the subset with the line and the construct, and `parse(emit(v)) == v` holds.
2. **Queries and reports.** `dangling`, `orphans`, `reach`, `path`, `neighbourhood`, `blocking`,
   `diff`; `report` text, JSON, card and dump; generated regions. *Accept when* each query has a case
   in the conformance corpus, and the dump is byte-identical across two builds of the same input.
3. **Stamps and derived states.** `digest`, `Stamp`, the derived states. *Accept when* a change to a
   predecessor moves a stamped node to `basis-changed` and a change inside a generated region moves
   nothing.
4. **The first host.** akmon's adapter: its pre-commit pipeline as alatyr data with its prose rendered
   into its pipeline document, a hook asking `may_write`, the traceability ontology and extractors,
   and the findings in its check command. Tracked in akmon, not here.
5. **The JavaScript twin**, passing the whole corpus.
6. **azvedi** adopts the core for its study plan with its own ontology (`unit`, `gap`, `requires`);
   what it needs from the core and does not find is a change here, with a corpus case.

## Not in scope

- An execution loop, parallelism, retries or a durable store: they belong to a runner or an
  orchestrator that asks alatyr.
- Any model call.
- Parsing a consumer's documents: extractors are the consumer's.

## Rejected alternatives

- **A graph in code (an agent-graph or workflow framework) as the source of a pipeline.** A model in a
  chat cannot read it, it cannot render prose, and a node that calls a model API itself bypasses the
  host's hooks. An orchestrator may convert an alatyr pipeline into such a framework; the pipeline stays
  alatyr data.
- **A stored graph or a state store.** It would be a second source of truth beside the artifacts. The
  graph is rebuilt from declarations; state is derived from evidence each time.
- **A general graph library as a dependency.** It brings no evidence, no ontology and no gate, and it
  breaks the stdlib-only rule; `graphlib` and a few indexed dicts carry what alatyr needs.
- **A status field an agent writes.** A record an agent writes about its own work adds no trust;
  every state is derived.
