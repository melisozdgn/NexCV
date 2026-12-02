from __future__ import annotations
import json, re
from pathlib import Path
from typing import Any, Literal

EntryType = Literal["project", "experience"]
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "career_bank.json"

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

def add_entry(*, title: str, entry_type: EntryType, summary: str, skills: list[str] | None = None, highlights: list[str] | None = None, role_or_context: str = "", period: str = "", entry_id: str | None = None) -> dict[str, Any]:
    entries = load_entries()
    existing_ids = {str(item.get("id", "")) for item in entries}
    prefix = "proj" if entry_type == "project" else "exp"
    base_id = entry_id.strip() if entry_id and entry_id.strip() else f"{prefix}-{_slugify(title)}"
    cid, idx = base_id, 2
    while cid in existing_ids:
        cid, idx = f"{base_id}-{idx}", idx + 1
    item = {"id": cid, "title": title.strip(), "entry_type": entry_type, "role_or_context": role_or_context.strip(), "period": period.strip(), "summary": summary.strip(), "skills": [s.strip() for s in (skills or []) if s and s.strip()], "highlights": [h.strip() for h in (highlights or []) if h and h.strip()]}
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

def retrieve_relevant_entries(job_description: str, top_k: int = 3) -> list[dict[str, Any]]:
    entries = load_entries()
    if not entries or top_k <= 0:
        return []
    q_lower = job_description.lower()
    q_tokens = _tokenize(q_lower)
    ranked = [(score_entry(e, q_tokens, q_lower), i, e) for i, e in enumerate(entries)]
    ranked.sort(key=lambda x: (-x[0], x[1]))
    pos = [x[2] for x in ranked if x[0] > 0]
    return pos[:top_k] if pos else [x[2] for x in ranked[:top_k]]
