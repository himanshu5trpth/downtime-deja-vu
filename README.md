<p align="center">
  <img src="assets/logo.png" alt="Downtime Déjà Vu logo" width="220" />
</p>

<h1 align="center">Downtime Déjà Vu</h1>

<p align="center"><em>The EHR came back. Did all the work come back?</em></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" /></a>
  <a href="https://github.com/himanshu5trpth/downtime-deja-vu/releases"><img src="https://img.shields.io/badge/Version-0.1.0-teal.svg" alt="Version 0.1.0" /></a>
  <a href="https://github.com/himanshu5trpth/downtime-deja-vu/actions/workflows/ci.yml"><img src="https://github.com/himanshu5trpth/downtime-deja-vu/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <a href="#install-and-quick-start"><img src="https://img.shields.io/badge/Platforms-Claude%20%7C%20Antigravity%20%7C%20ChatGPT%20%2F%20Codex%20%7C%20CLI-6366f1.svg" alt="Supported Platforms" /></a>
</p>

---

Counting every paper MAR and downtime slip after the servers wake up from their nap.

**Downtime Déjà Vu** (`downtime` / `/downtime`) is an independent neurosymbolic clinical-workflow plugin built for **Hospital clinical operations, clinical IT, unit managers**. It builds a tenant-isolated knowledge graph, role-labelled hypergraph, and acyclic dependency DAG over synthetic or authorized read-only workflow records, then enforces a deterministic metacognitive gate (`draft_gate`) that refuses to guess when evidence is missing, stale, or conflicting.

> [!IMPORTANT]
> **Intended Use & Safety Boundary:** Version `0.1.0` runs on synthetic fixtures and operates strictly as a **read-only or internal draft-only** evidence organizer. It never writes to an EHR, never diagnoses or triages patients, and never replaces institutional clinical safety pathways.

---

## Why it matters and who benefits

- **Clinicians & care teams:** Inspect exact source spans, timestamps, and explicit `unknown` states on one screen without extra popups.
- **Clinical informatics & IT teams:** Validate tenant isolation, idempotent replay, JSON-LD provenance, and SHACL constraints locally with zero external network calls.
- **Researchers & students:** Run reproducible ablation baselines comparing typed hypergraphs and abstention gates against flat summaries.

---

## How it works

<p align="center">
  <img src="assets/overview.png" alt="Downtime Déjà Vu Quick Overview" width="100%" />
</p>

---

## Install and quick start

### Claude

```bash
claude plugin marketplace add himanshu5trpth/downtime-deja-vu
claude plugin install downtime-deja-vu@himanshu5trpth
```

### Antigravity

```bash
git clone https://github.com/himanshu5trpth/downtime-deja-vu.git ~/.gemini/skills/downtime-deja-vu
```

Or add the repository directly in the **Antigravity** Plugins Manager using `.agents/plugins/marketplace.json`.

### ChatGPT / Codex

```bash
git clone https://github.com/himanshu5trpth/downtime-deja-vu.git
codex --skill ./downtime-deja-vu/skills/downtime/SKILL.md
```

### Direct ZIP / Python CLI

```bash
git clone https://github.com/himanshu5trpth/downtime-deja-vu.git
cd downtime-deja-vu
python skills/downtime/scripts/downtime.py --help
python skills/downtime/scripts/downtime.py compare --fixture fixtures/outage_conflict.json --verbose
```

### Commands & options

| Terminal command | Slash command | Purpose |
|---|---|---|
| `downtime compare` | `/downtime compare` | Run `compare` workflow projection and gate check |
| `downtime timeline` | `/downtime timeline` | Run `timeline` workflow projection and gate check |
| `downtime dag` | `/downtime dag` | Run `dag` workflow projection and gate check |
| `downtime review` | `/downtime review` | Run `review` workflow projection and gate check |
| `downtime export` | `/downtime export` | Run `export` workflow projection and gate check |

Supported flags: `--help`, `--version`, `--config <file>`, `--output <file>`, `--format <table|json|jsonld|markdown>`, `--verbose`, `--dry-run`.

---

## Live synthetic walkthrough

<p align="center">
  <img src="assets/walkthrough.gif" alt="Downtime Déjà Vu real CLI walkthrough" width="100%" />
</p>

---

## Detailed workflow and architecture

<p align="center">
  <img src="assets/architecture.png" alt="Downtime Déjà Vu Full Component Architecture" width="100%" />
</p>

1. **Scoped intake & hashing (`evidence_store.py`):** Every record requires a matching `tenant_id`, gets a canonical SHA-256 hash, preserves distinct effective vs. recorded vs. ingested UTC timestamps, and neutralizes embedded instruction text.
2. **Neurosymbolic representation (`neurosymbolic.py`):** Facts populate a typed Knowledge Graph, multi-participant context is preserved in a `QualifiedRelation` hypergraph, and prerequisites sit inside an acyclic `WorkflowDAG`.
3. **Metacognitive abstention (`draft_gate`):** Missing feeds map to `unknown` (`not_observed` only when declared scope is complete). Conflicts route to `review`. Unauthorized or cross-tenant inputs trigger `block`.
4. **Portable semantic export (`ontology_io.py`):** Serializes graphs to JSON-LD 1.1 using a fixed local `@context` (`ontology/context.jsonld`) and verifies structural invariants (`ontology/shapes.ttl`).

---

## Documentation & evaluation

- [Intended Use & Boundaries](docs/INTENDED_USE.md)
- [Ontology & Cardinality](docs/ONTOLOGY.md)
- [Safety Case & Hazard Register](docs/SAFETY_CASE.md)
- [FHIR & EHR Integration Matrix](docs/INTEGRATION.md)
- [Scientific Evaluation & Ablation Plan](docs/EVALUATION.md)
- [Worked Input/Output Examples](skills/downtime/references/worked-examples.md)

## License

MIT License — Copyright (c) 2026 Himanshu Tripathi. See [LICENSE](LICENSE).
