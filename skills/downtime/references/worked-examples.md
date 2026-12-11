# Worked Examples — Downtime Déjà Vu (`/downtime`)

## Example 1: Primary synthetic workflow (`outage_conflict.json`)

```bash
python skills/downtime/scripts/downtime.py compare --fixture fixtures/outage_conflict.json --verbose
```

- Verifies tenant isolation and SHA-256 source record provenance.
- Builds typed KG nodes and role-labelled `QualifiedRelation` hyperedges.
- Returns explicit gate status (`draft` or `review`) with owner accountability.

## Example 2: JSON-LD dry-run export

```bash
python skills/downtime/scripts/downtime.py export --fixture fixtures/outage_recovery.json --format jsonld --dry-run
```

- Emits local-context JSON-LD 1.1 (`@context` + `@graph`) validated against `ontology/shapes.ttl`.
