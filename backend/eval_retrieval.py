from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from app import rag_store  # noqa: E402

EVAL_CASES = [
    {
        "query": "AI Engineer building LLM pipelines, structured JSON outputs, and document parsing",
        "expected_id": "proj-nexcv-fullstack",
    },
    {
        "query": "Computer vision mobile application engineer for automated object detection and sorting",
        "expected_id": "proj-srws",
    },
    {
        "query": "Cybersecurity governance, regulatory audit automation, and data privacy compliance platform",
        "expected_id": "proj-logguard",
    },
    {
        "query": "Native desktop simulation UI developer with issue tracker synchronization and containerization",
        "expected_id": "exp-etc-swe",
    },
    {
        "query": "Enterprise web application developer working with relational databases and agile user stories",
        "expected_id": "exp-interprobe-swe",
    },
    {
        "query": "Python FastAPI engineer for retrieval-augmented generation and schema validation",
        "expected_id": "proj-logguard",
    },
    {
        "query": "Cross-platform Flutter and .NET backend developer with containerized microservices",
        "expected_id": "proj-srws",
    },
    {
        "query": "C++ Qt QML software engineer experienced in MVC architecture and REST integrations",
        "expected_id": "exp-etc-swe",
    },
]


def _lexical_only_retrieve(job_description: str, top_k: int = 3) -> list[str]:
    entries = rag_store.load_entries()
    if not entries or top_k <= 0:
        return []
    q_lower = job_description.lower()
    q_tokens = rag_store._tokenize(q_lower)
    ranked = sorted(
        range(len(entries)),
        key=lambda i: (-rag_store.score_entry(entries[i], q_tokens, q_lower), i),
    )
    pos = [entries[i] for i in ranked if rag_store.score_entry(entries[i], q_tokens, q_lower) > 0]
    chosen = pos[:top_k] if pos else [entries[i] for i in ranked[:top_k]]
    return [str(item.get("id", "")) for item in chosen]


def _reciprocal_rank(retrieved_ids: list[str], expected_id: str) -> float:
    for idx, rid in enumerate(retrieved_ids, start=1):
        if rid == expected_id:
            return 1.0 / idx
    return 0.0


def main() -> None:
    entries = rag_store.load_entries()
    print(f"Loaded {len(entries)} entries:", [e.get("id") for e in entries])

    lex_r1, hyb_r1 = [], []
    lex_r2, hyb_r2 = [], []
    lex_mrr, hyb_mrr = [], []
    latencies_ms: list[float] = []

    for case in EVAL_CASES:
        query = case["query"]
        expected = case["expected_id"]

        lex_ids = _lexical_only_retrieve(query, top_k=3)
        t0 = time.perf_counter()
        hyb_items = rag_store.retrieve_relevant_entries(query, top_k=3)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        hyb_ids = [str(item.get("id", "")) for item in hyb_items]

        lex_r1.append(1.0 if expected in lex_ids[:1] else 0.0)
        hyb_r1.append(1.0 if expected in hyb_ids[:1] else 0.0)
        lex_r2.append(1.0 if expected in lex_ids[:2] else 0.0)
        hyb_r2.append(1.0 if expected in hyb_ids[:2] else 0.0)
        lex_mrr.append(_reciprocal_rank(lex_ids, expected))
        hyb_mrr.append(_reciprocal_rank(hyb_ids, expected))
        latencies_ms.append(elapsed_ms)

        print(f"\nQuery: {query}")
        print(f"  Expected     : {expected}")
        print(f"  Lexical top-3: {lex_ids}")
        print(f"  Hybrid top-3 : {hyb_ids} ({elapsed_ms:.1f} ms)")

    n = len(EVAL_CASES)
    summary = {
        "eval_queries": n,
        "lexical_recall_at_1": round(sum(lex_r1) / n, 3),
        "hybrid_recall_at_1": round(sum(hyb_r1) / n, 3),
        "lexical_recall_at_2": round(sum(lex_r2) / n, 3),
        "hybrid_recall_at_2": round(sum(hyb_r2) / n, 3),
        "lexical_mrr": round(sum(lex_mrr) / n, 3),
        "hybrid_mrr": round(sum(hyb_mrr) / n, 3),
        "avg_hybrid_latency_ms": round(sum(latencies_ms) / n, 1),
    }

    print("\n=== Benchmark Summary ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()