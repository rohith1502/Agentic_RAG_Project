"""
Temporal Knowledge Graph Memory Module
Part of "Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments"

Implements an in-memory MultiDiGraph using NetworkX to manage temporal facts,
track entity-level lifecycle [valid_from, valid_to], and automatically resolve
functional conflicts by invalidating superseded relational edges.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple
import networkx as nx


def _normalize_timestamp(ts: Optional[str]) -> str:
    """Normalize timestamp string into a standardized ISO date or year format."""
    if not ts or str(ts).strip().upper() in ("PRESENT", "NOW", "CURRENT", "LATEST"):
        return "PRESENT"
    ts_str = str(ts).strip()
    # Try parsing common date formats
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m", "%Y"):
        try:
            dt = datetime.strptime(ts_str, fmt)
            if fmt == "%Y":
                return f"{dt.year:04d}-01-01"
            elif fmt == "%Y-%m":
                return f"{dt.year:04d}-{dt.month:02d}-01"
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ts_str


def _compare_timestamps(ts1: str, ts2: str) -> int:
    """
    Compare two timestamps.
    Returns: -1 if ts1 < ts2, 0 if ts1 == ts2, 1 if ts1 > ts2.
    'PRESENT' is treated as positive infinity.
    """
    if ts1 == "PRESENT" and ts2 == "PRESENT":
        return 0
    if ts1 == "PRESENT":
        return 1
    if ts2 == "PRESENT":
        return -1
    return (ts1 > ts2) - (ts1 < ts2)


class TemporalKnowledgeGraph:
    """
    In-memory Temporal Knowledge Graph built on NetworkX MultiDiGraph.
    Tracks entity nodes and directional relational edges with temporal validity
    intervals [valid_from, valid_to] and active status flags.
    """

    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def add_fact(
        self,
        subject: str,
        predicate: str,
        obj: str,
        timestamp: str,
        metadata: Optional[Dict[str, Any]] = None,
        entity_type_subject: str = "Entity",
        entity_type_object: str = "Entity",
    ) -> Dict[str, Any]:
        """
        Add a fact (subject, predicate, object) valid from `timestamp`.
        Checks for functional conflicts: If an active edge already exists for
        (subject, predicate) where existing_obj != obj, updates existing edge:
            is_active = False
            valid_to = timestamp
        Inserts new edge:
            is_active = True
            valid_from = timestamp
            valid_to = 'PRESENT'

        Returns dictionary with details of added fact and any invalidated facts.
        """
        subject = subject.strip()
        predicate = predicate.strip().upper().replace(" ", "_")
        obj = obj.strip()
        norm_timestamp = _normalize_timestamp(timestamp)
        if norm_timestamp == "PRESENT":
            norm_timestamp = datetime.now().strftime("%Y-%m-%d")

        # Ensure nodes exist
        if not self.graph.has_node(subject):
            self.graph.add_node(
                subject,
                label=subject,
                entity_type=entity_type_subject,
                created_at=norm_timestamp,
            )
        if not self.graph.has_node(obj):
            self.graph.add_node(
                obj,
                label=obj,
                entity_type=entity_type_object,
                created_at=norm_timestamp,
            )

        invalidated_facts: List[Dict[str, Any]] = []

        # Check for functional conflicts on outgoing edges from subject
        if self.graph.has_node(subject):
            for target in list(self.graph.successors(subject)):
                edge_dict = self.graph.get_edge_data(subject, target)
                if not edge_dict:
                    continue
                for edge_key, edge_attrs in list(edge_dict.items()):
                    if (
                        edge_attrs.get("is_active") is True
                        and edge_attrs.get("predicate") == predicate
                    ):
                        # If the target object is different or updated, invalidate older fact
                        if target != obj:
                            edge_attrs["is_active"] = False
                            edge_attrs["valid_to"] = norm_timestamp
                            invalidated_facts.append(
                                {
                                    "fact_id": edge_key,
                                    "subject": subject,
                                    "predicate": predicate,
                                    "object": target,
                                    "valid_from": edge_attrs.get("valid_from"),
                                    "valid_to": norm_timestamp,
                                    "is_active": False,
                                }
                            )

        # Generate unique fact ID
        fact_id = f"fact_{uuid.uuid4().hex[:10]}"

        # Insert new active edge
        edge_data = {
            "fact_id": fact_id,
            "predicate": predicate,
            "valid_from": norm_timestamp,
            "valid_to": "PRESENT",
            "is_active": True,
            "metadata": metadata or {},
        }

        self.graph.add_edge(subject, obj, key=fact_id, **edge_data)

        return {
            "status": "success",
            "fact_id": fact_id,
            "fact": {
                "subject": subject,
                "predicate": predicate,
                "object": obj,
                "valid_from": norm_timestamp,
                "valid_to": "PRESENT",
                "is_active": True,
            },
            "invalidated_facts": invalidated_facts,
        }

    def get_active_triplets(self) -> List[Dict[str, Any]]:
        """Return all edges where is_active == True."""
        active = []
        for u, v, key, data in self.graph.edges(keys=True, data=True):
            if data.get("is_active") is True:
                active.append(
                    {
                        "fact_id": key,
                        "subject": u,
                        "predicate": data.get("predicate"),
                        "object": v,
                        "valid_from": data.get("valid_from"),
                        "valid_to": data.get("valid_to"),
                        "is_active": True,
                        "metadata": data.get("metadata", {}),
                    }
                )
        return active

    def get_inactive_triplets(self) -> List[Dict[str, Any]]:
        """Return all superseded / invalidated edges."""
        inactive = []
        for u, v, key, data in self.graph.edges(keys=True, data=True):
            if data.get("is_active") is False:
                inactive.append(
                    {
                        "fact_id": key,
                        "subject": u,
                        "predicate": data.get("predicate"),
                        "object": v,
                        "valid_from": data.get("valid_from"),
                        "valid_to": data.get("valid_to"),
                        "is_active": False,
                        "metadata": data.get("metadata", {}),
                    }
                )
        return inactive

    def get_all_triplets(self) -> List[Dict[str, Any]]:
        """Return all edges in graph regardless of active status."""
        all_triplets = []
        for u, v, key, data in self.graph.edges(keys=True, data=True):
            all_triplets.append(
                {
                    "fact_id": key,
                    "subject": u,
                    "predicate": data.get("predicate"),
                    "object": v,
                    "valid_from": data.get("valid_from"),
                    "valid_to": data.get("valid_to"),
                    "is_active": data.get("is_active", True),
                    "metadata": data.get("metadata", {}),
                }
            )
        return all_triplets

    def query_temporal_subgraph(
        self,
        entity: Optional[str] = None,
        query_timestamp: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query facts from the temporal graph:
        - If query_timestamp is None: returns active facts (is_active == True) for entity (or all active facts if entity is None).
        - If query_timestamp is specified: returns facts valid at that timestamp where:
            valid_from <= query_timestamp < valid_to (or valid_from <= query_timestamp <= valid_to when valid_to != 'PRESENT').
        """
        norm_query_ts = _normalize_timestamp(query_timestamp) if query_timestamp else None
        results = []

        # Determine target edges to evaluate
        edges_to_check = []
        if entity:
            entity = entity.strip()
            # If exact node exists, check incident edges
            matched_nodes = [
                n for n in self.graph.nodes()
                if entity.lower() in str(n).lower()
            ]
            for n in matched_nodes:
                # Outgoing edges
                for _, v, key, data in self.graph.out_edges(n, keys=True, data=True):
                    edges_to_check.append((n, v, key, data))
                # Incoming edges
                for u, _, key, data in self.graph.in_edges(n, keys=True, data=True):
                    edges_to_check.append((u, n, key, data))
        else:
            edges_to_check = list(self.graph.edges(keys=True, data=True))

        # Deduplicate edges by key
        seen_keys: Set[str] = set()
        dedup_edges = []
        for u, v, key, data in edges_to_check:
            if key not in seen_keys:
                seen_keys.add(key)
                dedup_edges.append((u, v, key, data))

        for u, v, key, data in dedup_edges:
            valid_from = data.get("valid_from", "1900-01-01")
            valid_to = data.get("valid_to", "PRESENT")
            is_active = data.get("is_active", True)

            if norm_query_ts is None or norm_query_ts == "PRESENT":
                # Current state query: strictly active facts
                if is_active:
                    results.append(
                        {
                            "fact_id": key,
                            "subject": u,
                            "predicate": data.get("predicate"),
                            "object": v,
                            "valid_from": valid_from,
                            "valid_to": valid_to,
                            "is_active": True,
                        }
                    )
            else:
                # Historical temporal query: valid_from <= query_ts < valid_to
                # Extract year/date prefixes for comparison if needed
                q_ts = norm_query_ts
                vf = valid_from
                vt = valid_to

                # Check if valid_from <= q_ts
                from_cond = (_compare_timestamps(vf, q_ts) <= 0)
                
                # Check if q_ts <= vt (or q_ts < vt if vt != PRESENT)
                if vt == "PRESENT":
                    to_cond = True
                else:
                    # If valid_to is a date, check if query falls within interval
                    to_cond = (_compare_timestamps(q_ts, vt) <= 0)

                if from_cond and to_cond:
                    results.append(
                        {
                            "fact_id": key,
                            "subject": u,
                            "predicate": data.get("predicate"),
                            "object": v,
                            "valid_from": valid_from,
                            "valid_to": valid_to,
                            "is_active": is_active,
                        }
                    )

        return results

    def get_all_entities(self) -> List[Dict[str, Any]]:
        """Return all entity nodes with attributes."""
        entities = []
        for node, data in self.graph.nodes(data=True):
            entities.append(
                {
                    "name": node,
                    "label": data.get("label", node),
                    "entity_type": data.get("entity_type", "Entity"),
                    "created_at": data.get("created_at", ""),
                }
            )
        return entities

    def clear(self):
        """Clear all nodes and edges in graph."""
        self.graph.clear()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize graph to dictionary for persistence."""
        return {
            "nodes": [
                {"id": n, **data} for n, data in self.graph.nodes(data=True)
            ],
            "edges": [
                {"u": u, "v": v, "key": k, **data}
                for u, v, k, data in self.graph.edges(keys=True, data=True)
            ],
        }

    def from_dict(self, data: Dict[str, Any]):
        """Populate graph from dictionary representation."""
        self.clear()
        for node in data.get("nodes", []):
            nid = node.pop("id")
            self.graph.add_node(nid, **node)
        for edge in data.get("edges", []):
            u = edge.pop("u")
            v = edge.pop("v")
            k = edge.pop("key", None)
            if k:
                self.graph.add_edge(u, v, key=k, **edge)
            else:
                self.graph.add_edge(u, v, **edge)
