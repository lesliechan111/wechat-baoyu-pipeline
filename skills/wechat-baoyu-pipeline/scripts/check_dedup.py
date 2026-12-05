#!/usr/bin/env python3
"""Three-source deterministic deduplication checker for WeChat AI content pipeline.

Checks:
  1. <workspace>/topic_history.json
  2. <workspace>/topics/backlog.md
  3. <workspace>/topics/YYYY-MM-DD.md (all dated topic files)

Same topic with a different angle still counts as a duplicate and must be skipped.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path


def read_env_file_value(key: str) -> str | None:
    env_file = Path.home() / ".baoyu-skills" / ".env"
    if not env_file.exists():
        return None
    for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        k, v = stripped.split("=", 1)
        if k.strip() == key:
            val = v.strip().strip("'\"")
            return val or None
    return None


def default_workspace() -> str:
    env_val = os.environ.get("WECHAT_PIPELINE_WORKSPACE") or read_env_file_value("WECHAT_PIPELINE_WORKSPACE")
    if env_val:
        return env_val
    return str(Path.home() / "wechat-gzh-workspace")


def normalize(text: str) -> str:
    lowered = text.lower()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", lowered)


def tokenize(text: str) -> set[str]:
    lowered = text.lower()
    ascii_tokens = re.findall(r"[a-z]+[0-9]*(?:\.[0-9]+)?|[0-9]+(?:\.[0-9]+)?", lowered)
    cjk_runs = re.findall(r"[\u4e00-\u9fff]{2,}", lowered)
    tokens = set(t for t in ascii_tokens if len(t) >= 2)
    for run in cjk_runs:
        tokens.add(run)
        if len(run) >= 3:
            for i in range(len(run) - 1):
                tokens.add(run[i : i + 2])
    return tokens


def load_records(workspace: Path) -> list[dict]:
    records: list[dict] = []

    history_file = workspace / "topic_history.json"
    if history_file.exists():
        data = json.loads(history_file.read_text(encoding="utf-8"))
        for entry in data.get("topics", []):
            combined = " ".join(
                str(entry.get(k, "")) for k in ("slug", "title", "notes", "type")
            )
            records.append(
                {
                    "source": str(history_file),
                    "slug": entry.get("slug", ""),
                    "title": entry.get("title", ""),
                    "date": entry.get("date", ""),
                    "status": entry.get("status", ""),
                    "norm": normalize(combined),
                    "slug_norm": normalize(entry.get("slug", "")),
                    "title_norm": normalize(entry.get("title", "")),
                    "tokens": tokenize(combined),
                }
            )

    topics_dir = workspace / "topics"
    if topics_dir.exists():
        for md_file in sorted(topics_dir.glob("*.md")):
            lines = md_file.read_text(encoding="utf-8").splitlines()
            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if not stripped or stripped.startswith("<!--"):
                    continue
                if stripped.startswith(("#", "-", "*")) or "|" in stripped:
                    norm_line = normalize(stripped)
                    if len(norm_line) < 4:
                        continue
                    records.append(
                        {
                            "source": f"{md_file}:{idx}",
                            "slug": md_file.stem,
                            "title": stripped.lstrip("#-* ").strip(),
                            "date": md_file.stem if re.match(r"^\d{4}-\d{2}-\d{2}$", md_file.stem) else "",
                            "status": "backlog" if md_file.name == "backlog.md" else "daily_topic",
                            "norm": norm_line,
                            "slug_norm": "",
                            "title_norm": norm_line,
                            "tokens": tokenize(stripped),
                        }
                    )

    return records


def check_query(query: str, records: list[dict]) -> list[dict]:
    q_norm = normalize(query)
    q_tokens = tokenize(query)
    hits: list[dict] = []

    for rec in records:
        reason = None
        if q_norm and (
            (rec["slug_norm"] and (q_norm == rec["slug_norm"] or q_norm in rec["slug_norm"] or rec["slug_norm"] in q_norm))
            or (rec["title_norm"] and len(q_norm) >= 4 and (q_norm in rec["title_norm"] or rec["title_norm"] in q_norm))
            or (len(q_norm) >= 5 and q_norm in rec["norm"])
        ):
            reason = "exact_or_substring_match"
        elif q_tokens and rec["tokens"]:
            overlap = q_tokens & rec["tokens"]
            if len(overlap) >= 2 and (len(overlap) / max(len(q_tokens), 1)) >= 0.5:
                reason = f"token_overlap({','.join(sorted(overlap))})"

        if reason:
            hits.append(
                {
                    "reason": reason,
                    "source": rec["source"],
                    "slug": rec["slug"],
                    "title": rec["title"],
                    "date": rec["date"],
                    "status": rec["status"],
                }
            )
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description="Check topic candidates against 3 dedup sources.")
    parser.add_argument(
        "--workspace",
        default=default_workspace(),
        help="Pipeline workspace directory (default: $WECHAT_PIPELINE_WORKSPACE or ~/wechat-gzh-workspace)",
    )
    parser.add_argument(
        "--query",
        nargs="+",
        required=True,
        help="One or more topic names/slugs to check",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 2 if any query is a duplicate",
    )
    args = parser.parse_args()

    workspace = Path(os.path.expandvars(args.workspace)).expanduser().resolve()
    records = load_records(workspace)
    results = []
    any_dup = False

    for q in args.query:
        hits = check_query(q, records)
        is_dup = len(hits) > 0
        any_dup = any_dup or is_dup
        results.append(
            {
                "query": q,
                "duplicate": is_dup,
                "action": "SKIP_AND_CHANGE_TOPIC" if is_dup else "PASS",
                "matches": hits,
            }
        )

    output = {
        "workspace": str(workspace),
        "checked_sources": [
            str(workspace / "topic_history.json"),
            str(workspace / "topics/backlog.md"),
            str(workspace / "topics/YYYY-MM-DD.md"),
        ],
        "records_indexed": len(records),
        "results": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 2 if (args.strict and any_dup) else 0


if __name__ == "__main__":
    sys.exit(main())
