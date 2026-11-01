"""
Agentic Orchestrator Module
Part of "Agentic RAG with Temporal Knowledge Graph Memory for Dynamic Enterprise Environments"

Coordinates:
1. Triplet Extraction (Ollama qwen2.5:3b with robust JSON parsing & heuristic fallback).
2. Conflict Resolution & Synchronized Vector Invalidation (Graph Memory + Chroma Memory).
3. Temporal Synthesis (Current vs Historical routing, Context Pruning, Grounded Generation).
"""

import os
import json
import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import requests

from graph_memory import TemporalKnowledgeGraph
from vector_store import ChromaMemory
from document_parser import DocumentParser, DocumentChunker


class AgenticOrchestrator:
    """
    Orchestrates temporal ingestion, document parsing, graph-synchronized vector pruning,
    temporal reasoning routing, and grounded response synthesis.
    """

    def __init__(
        self,
        graph_memory: Optional[TemporalKnowledgeGraph] = None,
        vector_store: Optional[ChromaMemory] = None,
        ollama_url: str = "http://localhost:11434",
        model_name: str = "qwen2.5:3b",
        temperature: float = 0.0,
    ):
        self.graph = graph_memory if graph_memory is not None else TemporalKnowledgeGraph()
        self.vector_store = vector_store if vector_store is not None else ChromaMemory()
        self.ollama_url = ollama_url.rstrip("/")
        self.model_name = model_name
        self.temperature = temperature
        self._is_ollama_online: Optional[bool] = None
        self._last_health_check: float = 0.0

    def check_ollama_health(self) -> bool:
        """Check if local Ollama server is running and responsive (cached for 10s)."""
        now = datetime.now().timestamp()
        if self._is_ollama_online is not None and (now - self._last_health_check) < 10.0:
            return self._is_ollama_online
        
        self._last_health_check = now
        try:
            resp = requests.get(f"{self.ollama_url}/api/tags", timeout=0.8)
            self._is_ollama_online = (resp.status_code == 200)
        except Exception:
            self._is_ollama_online = False
        return self._is_ollama_online

    def _call_ollama(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Send generation request to Ollama endpoint with fast fallback."""
        if not self.check_ollama_health():
            return None

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "system": system_prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
            },
        }
        try:
            resp = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get("response", "")
        except Exception:
            self._is_ollama_online = False
        return None

    # ----------------------------------------------------------------------
    # Module A: Triplet Extraction
    # ----------------------------------------------------------------------
    def extract_triplet(
        self,
        document_text: str,
        doc_timestamp: str,
    ) -> List[Dict[str, str]]:
        """
        Extract relational triplets (subject, predicate, object, timestamp) from text.
        Tries Ollama first, cleans markdown fences, and uses heuristic fallback if necessary.
        """
        text = document_text.strip()
        timestamp = str(doc_timestamp).strip()

        system_prompt = (
            "You are an expert Information Extraction AI for enterprise knowledge graphs.\n"
            "Extract entity-relationship facts from the text as a JSON array of objects.\n"
            "Each object MUST have exact keys: 'subject', 'predicate', 'object', 'timestamp'.\n"
            "Predicate should be concise and uppercase with underscores (e.g. LEAD_BY, BUDGET, OFFICE_LOCATION, STATUS, TECH_STACK).\n"
            "Return ONLY valid JSON without markdown code blocks, explanations, or chatter."
        )

        user_prompt = (
            f"Document Timestamp: {timestamp}\n"
            f"Document Text:\n\"{text}\"\n\n"
            "Extract facts as JSON:"
        )

        ollama_response = self._call_ollama(user_prompt, system_prompt=system_prompt)
        
        if ollama_response:
            parsed = self._parse_json_triplets(ollama_response, default_timestamp=timestamp)
            if parsed:
                return parsed

        # Fallback heuristic parser
        return self._heuristic_extract_triplets(text, timestamp)

    def _parse_json_triplets(self, raw_text: str, default_timestamp: str) -> List[Dict[str, str]]:
        """Extract and sanitize JSON from LLM output, handling markdown blocks."""
        cleaned = raw_text.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = cleaned.strip()

        try:
            data = json.loads(cleaned)
            if isinstance(data, dict):
                data = [data]
            if isinstance(data, list):
                valid_triplets = []
                for item in data:
                    if isinstance(item, dict) and "subject" in item and "predicate" in item and "object" in item:
                        valid_triplets.append({
                            "subject": str(item["subject"]).strip(),
                            "predicate": str(item["predicate"]).strip().upper().replace(" ", "_"),
                            "object": str(item["object"]).strip(),
                            "timestamp": str(item.get("timestamp") or default_timestamp).strip(),
                        })
                if valid_triplets:
                    return valid_triplets
        except Exception:
            pass

        match = re.search(r"\[\s*\{.*?\}\s*\]", cleaned, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
                if isinstance(data, list):
                    return [
                        {
                            "subject": str(i["subject"]).strip(),
                            "predicate": str(i["predicate"]).strip().upper().replace(" ", "_"),
                            "object": str(i["object"]).strip(),
                            "timestamp": str(i.get("timestamp") or default_timestamp).strip(),
                        }
                        for i in data if "subject" in i and "predicate" in i and "object" in i
                    ]
            except Exception:
                pass

        return []

    def _heuristic_extract_triplets(self, text: str, timestamp: str) -> List[Dict[str, str]]:
        """Heuristic rule-based extractor for enterprise relationships when LLM is unavailable."""
        triplets = []

        # Pattern 1: Leadership / Management
        lead_match = re.search(
            r"(?:appointed\s+)?([A-Z][\w\s]+?)\s+(?:as\s+(?:the\s+)?(?:new\s+)?project\s+lead\s+(?:of|for)|replaced\s+[A-Za-z]+\s+as\s+(?:the\s+)?lead\s+(?:of|for)|leads|is\s+leading)\s+([A-Z][\w\s]+)",
            text,
            re.IGNORECASE,
        )
        if lead_match:
            person, project = lead_match.group(1).strip(), lead_match.group(2).strip()
            project = re.sub(r"\s+(?:on|in|as|with|effective).*$", "", project, flags=re.IGNORECASE)
            person = re.sub(r"^(?:on|in|effective)\s+[\d\-]+\s*,?\s*", "", person, flags=re.IGNORECASE)
            triplets.append({
                "subject": project,
                "predicate": "LEAD_BY",
                "object": person,
                "timestamp": timestamp,
            })

        # Pattern 1b: Project Alpha is led by Alice / Bob
        lead_match2 = re.search(
            r"([A-Z][\w\s]+?)\s+(?:is|was)\s+(?:led\s+by|headed\s+by|managed\s+by)\s+([A-Z][\w\s]+)",
            text,
            re.IGNORECASE,
        )
        if lead_match2 and not triplets:
            project, person = lead_match2.group(1).strip(), lead_match2.group(2).strip()
            person = re.sub(r"\s+(?:on|in|as|effective).*$", "", person, flags=re.IGNORECASE)
            triplets.append({
                "subject": project,
                "predicate": "LEAD_BY",
                "object": person,
                "timestamp": timestamp,
            })

        # Pattern 2: Budget
        budget_match = re.search(
            r"([A-Z][\w\s]+?)\s+(?:budget\s+(?:is|was|increased\s+to|allocated\s+at)|allocated\s+a\s+budget\s+of)\s*(\$[\d\.,]+[MBK]?|\d+[\w\s]*dollars)",
            text,
            re.IGNORECASE,
        )
        if budget_match:
            project, budget = budget_match.group(1).strip(), budget_match.group(2).strip()
            triplets.append({
                "subject": project,
                "predicate": "BUDGET",
                "object": budget,
                "timestamp": timestamp,
            })

        # Pattern 3: Tech Stack
        tech_match = re.search(
            r"([A-Z][\w\s]+?)\s+(?:tech(?:nology)?\s+stack\s+(?:is|migrated\s+to|standardized\s+on)|migrated\s+(?:its\s+stack\s+)?to)\s+([A-Za-z0-9\s,&+\-]+)",
            text,
            re.IGNORECASE,
        )
        if tech_match:
            project, tech = tech_match.group(1).strip(), tech_match.group(2).strip()
            tech = re.sub(r"\s+(?:in|on|effective).*$", "", tech, flags=re.IGNORECASE)
            triplets.append({
                "subject": project,
                "predicate": "TECH_STACK",
                "object": tech,
                "timestamp": timestamp,
            })

        # Pattern 4: Office Location / Headquarters
        loc_match = re.search(
            r"([A-Z][\w\s]+?)\s+(?:headquartered\s+in|office\s+location\s+(?:moved\s+to|is)|relocated\s+(?:its\s+office\s+)?to)\s+([A-Za-z0-9\s,]+)",
            text,
            re.IGNORECASE,
        )
        if loc_match:
            project, loc = loc_match.group(1).strip(), loc_match.group(2).strip()
            loc = re.sub(r"\s+(?:in|on|effective).*$", "", loc, flags=re.IGNORECASE)
            triplets.append({
                "subject": project,
                "predicate": "OFFICE_LOCATION",
                "object": loc,
                "timestamp": timestamp,
            })

        # Pattern 5: Status / Lifecycle
        status_match = re.search(
            r"([A-Z][\w\s]+?)\s+(?:status\s+(?:changed\s+to|is)|moved\s+to|entered\s+(?:the\s+)?stage)\s+([A-Za-z0-9\s\-]+)",
            text,
            re.IGNORECASE,
        )
        if status_match:
            project, status = status_match.group(1).strip(), status_match.group(2).strip()
            status = re.sub(r"\s+(?:in|on|effective).*$", "", status, flags=re.IGNORECASE)
            triplets.append({
                "subject": project,
                "predicate": "STATUS",
                "object": status,
                "timestamp": timestamp,
            })

        # If still no triplet found, generate a generic relation from first subject
        if not triplets:
            subj = text.split()[0] if text.split() else "Enterprise"
            triplets.append({
                "subject": subj,
                "predicate": "ASSOCIATED_WITH",
                "object": text[:50] + "...",
                "timestamp": timestamp,
            })

        return triplets

    # ----------------------------------------------------------------------
    # Module B: Conflict Resolution and Ingestion
    # ----------------------------------------------------------------------
    def resolve_conflict_and_ingest(
        self,
        text: str,
        doc_timestamp: str,
        structured_triplet: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        doc_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Pipeline:
        1. Extract or receive structured fact triplet(s).
        2. Ingest fact into TemporalKnowledgeGraph (which invalidates conflicting active edges).
        3. Synchronize invalidation with Vector Store (mark superseded chunks).
        4. Embed and store the new passage in ChromaMemory with rich source metadata.
        """
        doc_timestamp = str(doc_timestamp).strip()
        doc_id = doc_id or f"doc_{uuid.uuid4().hex[:8]}"

        if structured_triplet:
            triplets = [structured_triplet]
        else:
            triplets = self.extract_triplet(text, doc_timestamp)

        all_added = []
        all_invalidated = []
        superseded_chunk_ids = []

        primary_subject = ""
        primary_predicate = ""
        primary_object = ""

        # Prepare base metadata
        meta_dict = {
            "source_doc_id": doc_id,
            "raw_text": text[:200],
        }
        if metadata:
            meta_dict.update(metadata)

        for t in triplets:
            s = t.get("subject", "").strip()
            p = t.get("predicate", "").strip()
            o = t.get("object", "").strip()
            ts = t.get("timestamp", doc_timestamp).strip()

            if not s or not p or not o:
                continue

            if not primary_subject:
                primary_subject, primary_predicate, primary_object = s, p, o

            # Add to graph memory
            graph_res = self.graph.add_fact(
                subject=s,
                predicate=p,
                obj=o,
                timestamp=ts,
                metadata=meta_dict,
            )
            all_added.append(graph_res.get("fact"))

            # Handle invalidated facts and synchronize vector pruning
            invalidated = graph_res.get("invalidated_facts", [])
            if invalidated:
                all_invalidated.extend(invalidated)
                # Invalidate any vector chunks referencing this subject + predicate
                pruned_ids = self.vector_store.mark_chunks_by_predicate(subject=s, predicate=p)
                superseded_chunk_ids.extend(pruned_ids)

        # Vector chunk metadata
        chunk_meta = {
            "triplet_count": len(triplets),
            "has_conflict": len(all_invalidated) > 0,
        }
        if metadata:
            chunk_meta.update(metadata)

        # Ingest text passage into ChromaDB
        self.vector_store.add_chunk(
            doc_id=doc_id,
            text=text,
            timestamp=doc_timestamp,
            metadata=chunk_meta,
            subject=primary_subject,
            predicate=primary_predicate,
            obj=primary_object,
        )

        return {
            "status": "success",
            "doc_id": doc_id,
            "text": text,
            "timestamp": doc_timestamp,
            "triplets_added": all_added,
            "facts_invalidated": all_invalidated,
            "superseded_chunk_ids": list(set(superseded_chunk_ids)),
            "metadata": chunk_meta,
        }

    # ----------------------------------------------------------------------
    # Module B2: Multi-Document Parsing and Batch Ingestion
    # ----------------------------------------------------------------------
    def ingest_documents(
        self,
        files: List[Any],
        default_timestamp: Optional[str] = None,
        progress_callback: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Parses multiple uploaded files (PDF, DOCX, TXT, MD, CSV), extracts chunks
        with complete source tracking, extracts triplets, resolves temporal conflicts,
        and indexes everything into the Graph and Vector Memory.
        """
        all_added_facts = []
        all_invalidated_facts = []
        all_chunk_ids = []
        file_summaries = []

        total_files = len(files)

        for f_idx, f_item in enumerate(files):
            # Extract filename and raw bytes
            if hasattr(f_item, "name"):
                fname = f_item.name
                f_bytes = f_item.getvalue() if hasattr(f_item, "getvalue") else f_item.read()
            elif isinstance(f_item, str):
                fname = os.path.basename(f_item)
                with open(f_item, "rb") as fp:
                    f_bytes = fp.read()
            elif isinstance(f_item, tuple) and len(f_item) >= 2:
                fname, f_bytes = f_item[0], f_item[1]
            else:
                continue

            if progress_callback:
                progress_callback(f_idx / max(total_files, 1), f"Parsing {fname}...")

            # 1. Parse document
            parsed = DocumentParser.parse(f_bytes, filename=fname)

            # 2. Chunk document
            chunks = DocumentChunker.chunk_document(parsed, default_timestamp=default_timestamp)

            file_facts_added = 0
            file_facts_invalidated = 0

            # 3. Ingest each chunk
            for c_idx, ch in enumerate(chunks):
                chunk_id = ch["chunk_id"]
                chunk_text = ch["text"]
                chunk_ts = ch["timestamp"]
                chunk_meta = {
                    "source_file": ch["source_file"],
                    "file_type": ch["file_type"],
                    "file_size": ch["file_size"],
                    "section_or_page": ch["section_or_page"],
                    "chunk_index": ch["chunk_index"],
                    "total_chunks": ch["total_chunks"],
                }

                res = self.resolve_conflict_and_ingest(
                    text=chunk_text,
                    doc_timestamp=chunk_ts,
                    metadata=chunk_meta,
                    doc_id=chunk_id,
                )

                all_added_facts.extend(res.get("triplets_added", []))
                all_invalidated_facts.extend(res.get("facts_invalidated", []))
                all_chunk_ids.append(chunk_id)

                file_facts_added += len(res.get("triplets_added", []))
                file_facts_invalidated += len(res.get("facts_invalidated", []))

            file_summaries.append({
                "filename": fname,
                "extension": parsed.get("extension", ""),
                "size_bytes": parsed.get("size_bytes", 0),
                "chunks_count": len(chunks),
                "facts_added": file_facts_added,
                "facts_invalidated": file_facts_invalidated,
            })

        if progress_callback:
            progress_callback(1.0, "Processing complete!")

        return {
            "status": "success",
            "total_files": len(file_summaries),
            "total_chunks": len(all_chunk_ids),
            "total_facts_added": len(all_added_facts),
            "total_facts_invalidated": len(all_invalidated_facts),
            "file_summaries": file_summaries,
            "added_facts": all_added_facts,
            "invalidated_facts": all_invalidated_facts,
        }

    # ----------------------------------------------------------------------
    # Module C: Temporal Routing and Answer Synthesis
    # ----------------------------------------------------------------------
    def detect_temporal_intent(self, query_text: str, explicit_timestamp: Optional[str] = None) -> Tuple[str, Optional[str]]:
        """
        Classifies query into 'CURRENT' vs 'HISTORICAL' and extracts target timestamp/year.
        """
        if explicit_timestamp and str(explicit_timestamp).strip().upper() not in ("", "NONE", "PRESENT"):
            norm_ts = str(explicit_timestamp).strip()
            return f"HISTORICAL ({norm_ts})", norm_ts

        # Detect year in query string (e.g. 2024, 2025, 2023)
        year_match = re.search(r"\b(20\d\d)\b", query_text)
        if year_match:
            year = year_match.group(1)
            # Check if query asks for historical information
            return f"HISTORICAL ({year})", f"{year}-01-01"

        # Detect keywords indicating past/history
        past_keywords = ["previously", "initially", "originally", "in the past", "formerly", "who was", "earlier", "history of"]
        if any(kw in query_text.lower() for kw in past_keywords):
            return "HISTORICAL (PAST)", "1900-01-01"

        return "CURRENT", None

    def _identify_target_predicates(self, query_text: str) -> List[str]:
        """Maps query terminology to expected Temporal Knowledge Graph predicates."""
        q = query_text.lower()
        target_preds = []

        # Leadership / Personnel
        if any(w in q for w in ["lead", "leads", "leading", "leader", "who", "manager", "head", "headed", "director", "ceo", "person"]):
            target_preds.append("LEAD_BY")

        # Budget / Financial
        if any(w in q for w in ["budget", "cost", "money", "funding", "fund", "allocated", "dollar", "$", "financial", "amount"]):
            target_preds.append("BUDGET")

        # Technology / Stack
        if any(w in q for w in ["tech", "technology", "stack", "language", "database", "postgres", "rust", "python", "framework", "architecture"]):
            target_preds.append("TECH_STACK")

        # Location / Office / HQ
        if any(w in q for w in ["where", "location", "office", "headquarter", "headquarters", "hq", "city", "relocate", "relocated", "lab", "building"]):
            target_preds.append("OFFICE_LOCATION")

        # Status / Lifecycle
        if any(w in q for w in ["status", "stage", "phase", "progress", "state", "production", "planning"]):
            target_preds.append("STATUS")

        return target_preds

    def synthesize_answer(
        self,
        query_text: str,
        query_timestamp: Optional[str] = None,
        top_k_chunks: int = 3,
    ) -> Dict[str, Any]:
        """
        Executes Temporal Agentic RAG:
        1. Classifies query intent (Current State vs Historical Point-in-Time).
        2. Retrieves accurate subgraph facts from TemporalKnowledgeGraph.
        3. Ranks and matches facts with query intent.
        4. Retrieves active / temporally pruned context passages from ChromaMemory.
        5. Synthesizes a clean, grounded, contradiction-free answer using Ollama or fallback engine.
        """
        query_text = query_text.strip()
        temporal_mode, target_ts = self.detect_temporal_intent(query_text, query_timestamp)

        # 1. Retrieve Graph Facts
        is_historical = (target_ts is not None and target_ts != "PRESENT")
        
        # Subgraph search
        graph_facts = self.graph.query_temporal_subgraph(
            entity=None,
            query_timestamp=target_ts if is_historical else None,
        )

        # Rank facts by predicate match and query keyword overlap
        target_predicates = self._identify_target_predicates(query_text)
        query_words = set(re.findall(r"\w+", query_text.lower()))

        def fact_score(f: Dict[str, Any]) -> Tuple[int, str]:
            score = 0
            p = f.get("predicate", "").upper()
            s = f.get("subject", "").lower()
            o = f.get("object", "").lower()

            if p in target_predicates:
                score += 10
            for w in query_words:
                if len(w) > 2:
                    if w in s:
                        score += 3
                    if w in o:
                        score += 3
                    if w in p.lower():
                        score += 2
            # Use valid_from for recency tiebreaker
            return (score, f.get("valid_from", ""))

        sorted_facts = sorted(graph_facts, key=fact_score, reverse=True)
        relevant_graph_facts = [f for f in sorted_facts if fact_score(f)[0] > 0]
        if not relevant_graph_facts:
            relevant_graph_facts = sorted_facts[:4]

        # 2. Retrieve Vector Context (pruning superseded chunks for current queries)
        vector_results = self.vector_store.search(
            query=query_text,
            top_k=top_k_chunks,
            include_superseded=is_historical,
        )

        # Baseline comparison context
        baseline_results = self.vector_store.search_all_for_comparison(
            query=query_text,
            top_k=top_k_chunks,
        )
        stale_chunks_suppressed = [
            b for b in baseline_results if b.get("is_superseded") and not is_historical
        ]

        # 3. Format Prompt
        facts_context_str = "\n".join([
            f"- ({f['subject']}) --[{f['predicate']}]--> ({f['object']}) [Valid: {f['valid_from']} to {f['valid_to']}, Active: {f.get('is_active', True)}]"
            for f in relevant_graph_facts
        ]) or "No direct graph facts found."

        vector_context_entries = []
        for v in vector_results:
            m = v.get("metadata", {})
            src_info = f" | Source: {m.get('source_file')}" if m.get("source_file") else ""
            sec_info = f" ({m.get('section_or_page')})" if m.get("section_or_page") else ""
            vector_context_entries.append(
                f"- [Doc: {v['doc_id']}{src_info}{sec_info} | Date: {v['timestamp']}]: {v['text']}"
            )
        vector_context_str = "\n".join(vector_context_entries) or "No text passages retrieved."

        system_prompt = (
            "You are an enterprise AI reasoning system with Temporal Knowledge Graph memory.\n"
            "Answer the user's question directly, cleanly, and strictly grounded in the provided facts.\n"
            "Rules:\n"
            "1. Give precedence to the Temporal Knowledge Graph facts over conflicting text passages.\n"
            "2. State the primary answer directly in the first sentence with clear dates.\n"
            "3. If the query asks for current state, use only active facts. If it asks about a historical date, use the state valid at that date.\n"
            "4. Never mention outdated facts unless specifically asked about history."
        )

        user_prompt = (
            f"Query Temporal Mode: {temporal_mode}\n"
            f"User Question: {query_text}\n\n"
            f"=== VERIFIED TEMPORAL GRAPH FACTS ===\n{facts_context_str}\n\n"
            f"=== RETRIEVED DOCUMENT CHUNKS (PRUNED) ===\n{vector_context_str}\n\n"
            "Provide a direct, grounded, clean answer:"
        )

        prompt_chars = len(system_prompt) + len(user_prompt)
        prompt_tokens_est = int(prompt_chars / 4)

        baseline_chars = prompt_chars + sum(len(s.get("text", "")) for s in stale_chunks_suppressed)
        baseline_tokens_est = int(baseline_chars / 4)
        tokens_saved = max(0, baseline_tokens_est - prompt_tokens_est)

        # 4. Generate Answer
        llm_response = self._call_ollama(user_prompt, system_prompt=system_prompt)
        
        if not llm_response:
            llm_response = self._fallback_grounded_synthesis(
                query_text=query_text,
                temporal_mode=temporal_mode,
                graph_facts=relevant_graph_facts,
                vector_chunks=vector_results,
                is_historical=is_historical,
                target_ts=target_ts,
            )

        execution_trace = {
            "query": query_text,
            "temporal_mode": temporal_mode,
            "target_timestamp": target_ts,
            "graph_facts_count": len(relevant_graph_facts),
            "vector_chunks_count": len(vector_results),
            "stale_chunks_suppressed_count": len(stale_chunks_suppressed),
            "tokens_saved": tokens_saved,
            "tokens_estimated": prompt_tokens_est,
            "ollama_used": (self._is_ollama_online is True),
        }

        return {
            "answer": llm_response,
            "temporal_mode": temporal_mode,
            "relevant_graph_facts": relevant_graph_facts,
            "vector_chunks": vector_results,
            "stale_chunks_suppressed": stale_chunks_suppressed,
            "execution_trace": execution_trace,
            "prompt_tokens": prompt_tokens_est,
            "tokens_saved": tokens_saved,
        }

    def _fallback_grounded_synthesis(
        self,
        query_text: str,
        temporal_mode: str,
        graph_facts: List[Dict[str, Any]],
        vector_chunks: List[Dict[str, Any]],
        is_historical: bool,
        target_ts: Optional[str],
    ) -> str:
        """Deterministic, grammatically clean, grounded synthesis when Ollama is offline."""
        if not graph_facts and not vector_chunks:
            return "No verified facts or document records found matching this query in enterprise memory."

        if not graph_facts:
            best_chunk = vector_chunks[0]
            src = best_chunk.get("metadata", {}).get("source_file", "Enterprise Documents")
            return f"Based on {src} (dated {best_chunk.get('timestamp', 'N/A')}):\n\n{best_chunk.get('text')}"

        # Top relevant fact
        primary_fact = graph_facts[0]
        subj = primary_fact.get("subject", "Entity")
        pred = primary_fact.get("predicate", "").upper()
        obj = primary_fact.get("object", "")
        vf = primary_fact.get("valid_from", "N/A")
        vt = primary_fact.get("valid_to", "PRESENT")

        year_str = target_ts[:4] if target_ts else "that historical period"

        # Formulate clean, natural English phrasing
        if pred == "LEAD_BY":
            if is_historical:
                answer = f"In {year_str}, **{obj}** was leading **{subj}** (effective from {vf} until {vt})."
            else:
                answer = f"**{obj}** is currently leading **{subj}** (effective from {vf} to PRESENT)."

        elif pred == "BUDGET":
            if is_historical:
                answer = f"In {year_str}, the allocated budget for **{subj}** was **{obj}** (effective from {vf} until {vt})."
            else:
                answer = f"The current budget allocated to **{subj}** is **{obj}** (effective from {vf} to PRESENT)."

        elif pred == "TECH_STACK":
            if is_historical:
                answer = f"In {year_str}, **{subj}** was using **{obj}** as its technology stack (effective from {vf} until {vt})."
            else:
                answer = f"**{subj}** is currently using **{obj}** as its technology stack (effective from {vf} to PRESENT)."

        elif pred == "OFFICE_LOCATION":
            if is_historical:
                answer = f"In {year_str}, **{subj}** was located at **{obj}** (effective from {vf} until {vt})."
            else:
                answer = f"**{subj}** is currently located at **{obj}** (effective from {vf} to PRESENT)."

        elif pred == "STATUS":
            if is_historical:
                answer = f"In {year_str}, the status of **{subj}** was **{obj}** (effective from {vf} until {vt})."
            else:
                answer = f"The current status of **{subj}** is **{obj}** (effective from {vf} to PRESENT)."

        else:
            p_clean = pred.replace("_", " ").lower()
            if is_historical:
                answer = f"In {year_str}, **{subj}** had {p_clean} **{obj}** (valid from {vf} until {vt})."
            else:
                answer = f"As of current enterprise records (effective {vf} to PRESENT), **{subj}** has {p_clean} **{obj}**."

        # If user asked a broad or general query (e.g. "all facts", "overview", "what is"), list extra facts
        query_words = set(re.findall(r"\w+", query_text.lower()))
        is_broad_query = any(w in query_words for w in ["all", "overview", "summary", "everything", "details", "update"])
        
        if is_broad_query and len(graph_facts) > 1:
            extra_lines = []
            for f in graph_facts[1:5]:
                extra_lines.append(f"• **{f['predicate'].replace('_', ' ').title()}:** {f['object']} *(Valid: {f['valid_from']} → {f['valid_to']})*")
            answer += "\n\n**Additional Timeline Details:**\n" + "\n".join(extra_lines)

        return answer
