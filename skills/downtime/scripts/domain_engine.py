"""Domain engine for Downtime Déjà Vu (downtime)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from evidence_store import EvidenceStore, SourceRecord, TenantIsolationError
from neurosymbolic import (
    GateDecision,
    GateInput,
    KGNode,
    KnowledgeHyperGraph,
    QualifiedRelation,
    WorkflowDAG,
    check_required_event,
    draft_gate,
    sanitize_untrusted_text,
)
from ontology_io import export_jsonld, validate_graph_shapes

SKILL_NAME = 'Downtime Déjà Vu'
SKILL_SLUG = 'downtime-deja-vu'
ALIAS = 'downtime'
VERSION = "0.1.0"
QUIP = 'Counting every paper MAR and downtime slip after the servers wake up from their nap.'


def run_workflow(
    data: Dict[str, Any],
    subcommand: str = 'compare',
    dry_run: bool = False,
    config: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    tenant_id = str(data.get("tenant_id") or (config or {}).get("tenant_id") or "")
    subject_id = str(data.get("subject_id") or "")
    policy_version = data.get("policy_version")
    feed_current = bool(data.get("feed_current", False))
    scope_complete = bool(data.get("scope_complete", False))

    if not tenant_id:
        raise TenantIsolationError("Missing tenant_id; cross-tenant guard blocked execution.")

    store = EvidenceStore(tenant_id=tenant_id)
    graph = KnowledgeHyperGraph(tenant_id=tenant_id)
    dag = WorkflowDAG()

    dt_events = data.get("downtime_events", [])
    rec_map = {e["id"]: e for e in data.get("recovered_events", [])}
    findings = []
    issue_found = False
    for e in dt_events:
        eid = e["id"]
        src = SourceRecord(tenant_id=tenant_id, subject_id=subject_id, record_id=eid, record_type="DowntimeEvent", version="1", effective_at=e["time"], recorded_at=e["time"], payload=e)
        store.add_record(src)
        graph.add_node(KGNode(eid, "DowntimeEvent", e["label"], {"owner": e.get("owner", "ops")}))
        if eid not in rec_map:
            issue_found = True
            st = "unknown" if (not feed_current or not scope_complete) else "not_observed"
            findings.append({"kind": "missing_in_recovery", "status": st, "item": eid, "detail": f"'{e['label']}' recorded during outage ({e['time']}) not observed in recovered EHR snapshot.", "owner": e.get("owner", "unit-ops")})
        elif rec_map[eid]["hash"] != e["hash"]:
            issue_found = True
            findings.append({"kind": "replay_hash_conflict", "status": "conflicting", "item": eid, "detail": f"Recovered event differs from downtime manifest ({e['label']} vs {rec_map[eid]['label']}); needs human reconciliation.", "owner": e.get("owner", "unit-ops")})
            graph.add_hyperedge(QualifiedRelation(f"rec-{eid}", "ReplayConflict", {"downtime": f"dt:{eid}", "recovered": f"rec:{rec_map[eid]['id']}"}, (eid,), "downtime-recovery", str(policy_version or "v1"), "conflicting"))
        else:
            findings.append({"kind": "reconciled", "status": "observed", "item": eid, "detail": f"'{e['label']}' hash-verified in recovered EHR snapshot.", "owner": "none"})

    decision = draft_gate(GateInput(
        tenant_matches=True,
        subject_verified=bool(subject_id),
        authorized=True,
        source_current=feed_current,
        evidence_complete=scope_complete and not issue_found,
        conflict_present=issue_found,
        policy_version_known=bool(policy_version),
    ))

    repo_root = Path(__file__).resolve().parents[3]
    ctx_path = repo_root / "ontology" / "context.jsonld"
    if not ctx_path.exists():
        ctx_path = Path(__file__).resolve().parents[1] / "assets" / "context.jsonld"
    jsonld = export_jsonld(graph, ctx_path)
    shape_errors = validate_graph_shapes(jsonld)
    if shape_errors:
        decision = GateDecision.REVIEW

    return {
        "skill": SKILL_NAME,
        "slug": SKILL_SLUG,
        "alias": ALIAS,
        "version": VERSION,
        "subcommand": subcommand,
        "dry_run": dry_run,
        "tenant_id": tenant_id,
        "subject_id": subject_id,
        "decision": decision.value,
        "feed_current": feed_current,
        "scope_complete": scope_complete,
        "findings": findings,
        "shape_errors": shape_errors,
        "record_count": len(store.all_records()),
        "node_count": len(graph.nodes),
        "hyperedge_count": len(graph.hyperedges),
        "jsonld": jsonld,
    }
