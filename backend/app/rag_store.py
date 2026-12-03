from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any, Literal

from google import genai

EntryType = Literal["project", "experience"]
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "career_bank.json"
DEFAULT_EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
RRF_K = 20
LEXICAL_WEIGHT = 0.35
SEMANTIC_WEIGHT = 0.65

_EMBED_CACHE: dict[str, list[float]] = {}
_GENAI_CLIENT: genai.Client | None = None
_GENAI_CLIENT_KEY: str = ""


def _ensure_store() -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_PATH.exists():
        DATA_PATH.write_text("[]\n", encoding="utf-8")


def load_entries() -> list[dict[str, Any]]:
    _ensure_store()
    raw = DATA_PATH.read_text(encoding="utf-8-sig").strip()
    data = json.loads(raw) if raw else []
    return data if isinstance(data, list) else []


def save_entries(entries: list[dict[str, Any]]) -> None:
    _ensure_store()
    DATA_PATH.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def list_entries() -> list[dict[str, Any]]:
    return load_entries()


def _slugify(text: str) -> str:
    return re.sub(r"[a-z0-9]+", "-", text.lower()).strip("-") or "entry"


def add_entry(
    *,
    title: str,
    entry_type: EntryType,
    summary: str,
    skills: list[str] | None = None,
    highlights: list[str] | None = None,
    role_or_context: str = "",
    period: str = "",
    entry_id: str | None = None,
) -> dict[str, Any]:
    entries = load_entries()
    existing_ids = {str(item.get("id", "")) for item in entries}
    prefix = "proj" if entry_type == "project" else "exp"
    base_id = entry_id.strip() if entry_id and entry_id.strip() else f"{prefix}-{_slugify(title)}"
    cid, idx = base_id, 2
    while cid in existing_ids:
        cid, idx = f"{base_id}-{idx}", idx + 1
    item = {
        "id": cid,
        "title": title.strip(),
        "entry_type": entry_type,
        "role_or_context": role_or_context.strip(),
        "period": period.strip(),
        "summary": summary.strip(),
        "skills": [s.strip() for s in (skills or []) if s and s.strip()],
        "highlights": [h.strip() for h in (highlights or []) if h and h.strip()],
    }
    entries.append(item)
    save_entries(entries)
    return item


def _tokenize(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9çğıöşü+#.-]{2,}", text.lower())}


def score_entry(entry: dict[str, Any], q_tokens: set[str], q_lower: str) -> float:
    if not q_tokens:
        return 0.0
    sc = 0.0
    for sk in [str(s).lower() for s in (entry.get("skills") or [])]:
        if sk and sk in q_lower:
            sc += 4.0
        sc += 2.5 * len(_tokenize(sk) & q_tokens)
    for field, w in [("title", 2.0), ("role_or_context", 1.5), ("summary", 1.5)]:
        sc += w * len(_tokenize(str(entry.get(field, "")).lower()) & q_tokens)
    sc += 1.5 * len(_tokenize(" ".join(str(h).lower() for h in (entry.get("highlights") or []))) & q_tokens)
    return sc


def _doc(entry: dict[str, Any]) -> str:
    skills = ", ".join(str(x) for x in (entry.get("skills") or []))
    highlights = " ".join(str(x) for x in (entry.get("highlights") or []))
    return (
        f"{entry.get('title', '')} | {entry.get('role_or_context', '')} | "
        f"{skills} | {entry.get('summary', '')} | {highlights}"
    )


def _fp(text: str) -> str:
    return hashlib.sha256(f"{DEFAULT_EMBEDDING_MODEL}:{text}".encode("utf-8")).hexdigest()


def _cos(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    norm_a = math.sqrt(sum(x * x for x in vec_a))
    norm_b = math.sqrt(sum(y * y for y in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(vec_a, vec_b)) / (norm_a * norm_b)


def _get_genai_client(api_key: str) -> genai.Client:
    global _GENAI_CLIENT, _GENAI_CLIENT_KEY
    if _GENAI_CLIENT is None or _GENAI_CLIENT_KEY != api_key:
        _GENAI_CLIENT = genai.Client(api_key=api_key)
        _GENAI_CLIENT_KEY = api_key
    return _GENAI_CLIENT


def _embed(texts: list[str]) -> list[list[float]] | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or not texts:
        return None
    try:
        client = _get_genai_client(api_key)
        res = client.models.embed_content(
            model=DEFAULT_EMBEDDING_MODEL,
            contents=texts,
        )
        out = [
            [float(v) for v in (getattr(emb, "values", None) or [])]
            for emb in (getattr(res, "embeddings", None) or [])
        ]
        return out if (len(out) == len(texts) and all(out)) else None
    except Exception:
        return None


def _entry_vecs(entries: list[dict[str, Any]]) -> list[list[float]] | None:
    docs = [_doc(e) for e in entries]
    fps = [_fp(d) for d in docs]
    missing = [i for i, fp in enumerate(fps) if fp not in _EMBED_CACHE]
    if missing:
        fetched = _embed([docs[i] for i in missing])
        if not fetched:
            return None
        for idx, vec in zip(missing, fetched):
            _EMBED_CACHE[fps[idx]] = vec
    return [_EMBED_CACHE[fp] for fp in fps]


def retrieve_relevant_entries(job_description: str, top_k: int = 3) -> list[dict[str, Any]]:
    entries = load_entries()
    if not entries or top_k <= 0:
        return []

    q_lower = job_description.lower()
    q_tokens = _tokenize(q_lower)
    lex_ranked = sorted(
        range(len(entries)),
        key=lambda i: (-score_entry(entries[i], q_tokens, q_lower), i),
    )

    entry_vecs = _entry_vecs(entries)
    query_vecs = _embed([job_description]) if entry_vecs else None
    if not entry_vecs or not query_vecs:
        pos = [entries[i] for i in lex_ranked if score_entry(entries[i], q_tokens, q_lower) > 0]
        return pos[:top_k] if pos else [entries[i] for i in lex_ranked[:top_k]]

    q_vec = query_vecs[0]
    sem_ranked = sorted(
        range(len(entries)),
        key=lambda i: (-_cos(q_vec, entry_vecs[i]), i),
    )

    lex_rank = {idx: r + 1 for r, idx in enumerate(lex_ranked)}
    sem_rank = {idx: r + 1 for r, idx in enumerate(sem_ranked)}

    fused = sorted(
        range(len(entries)),
        key=lambda i: (
            -(
                LEXICAL_WEIGHT / (RRF_K + lex_rank[i])
                + SEMANTIC_WEIGHT / (RRF_K + sem_rank[i])
            ),
            i,
        ),
    )
    return [entries[i] for i in fused[:top_k]]