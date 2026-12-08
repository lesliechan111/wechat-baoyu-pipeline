#!/usr/bin/env python3
"""Safe config reader for wechat-baoyu-pipeline.

Reads non-secret settings from ~/.baoyu-skills/.env (and environment overrides)
and outputs structured JSON for Agents, NEVER printing ARK_API_KEY,
WECHAT_APP_ID, or WECHAT_APP_SECRET values.
"""

import json
import os
import sys
from pathlib import Path

SECRET_KEYS = {"ARK_API_KEY", "WECHAT_APP_ID", "WECHAT_APP_SECRET"}

DEFAULTS = {
    "SEEDREAM_IMAGE_MODEL": "doubao-seedream-5-0-flash-260915",
    "SEEDREAM_BASE_URL": "https://ark.cn-beijing.volces.com/api/v3",
    "IMAGE_QUALITY": "normal",
    "IMAGE_MODE": "budget-editorial",
    "COVER_STRATEGY": "official-first",
    "BODY_DIAGRAM_STRATEGY": "local-card",
    "MAX_AI_IMAGES_PER_ARTICLE": "1",
    "AI_VISUAL_STYLE": "editorial-photo",
    "AI_CUSTOM_STYLE_PROMPT": "",
    "BAN_CYBER_NEON_CLICHE": "true",
    "BAN_AI_HUMAN_PORTRAITS": "true",
    "ZERO_NOISE_CAPTIONS": "true",
    "WECHAT_PUBLISH_METHOD": "api",
    "WECHAT_DEFAULT_COVER": "~/.baoyu-skills/default-cover",
    "ARTICLE_WORD_COUNT": "2000-3500",
    "TOPIC_MODE": "radar",
    "TOPIC_ACCOUNT_STAGE": "new",
    "WECHAT_PIPELINE_WORKSPACE": "~/wechat-gzh-workspace",
    "WECHAT_DEFAULT_AUTHOR": "",
}


def parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        key = k.strip()
        val = v.strip()
        # Strip inline comments when not quoted
        if val and val[0] not in ("'", '"') and " #" in val:
            val = val.split(" #", 1)[0].strip()
        val = val.strip("'\"")
        values[key] = val
    return values


def to_bool(val: str) -> bool:
    return val.strip().lower() in ("1", "true", "yes", "on")


def to_int(val: str, fallback: int) -> int:
    try:
        return max(0, int(val.strip()))
    except ValueError:
        return fallback


def parse_word_count(raw: str, default_min: int = 2000, default_max: int = 3500) -> tuple[str, int, int]:
    cleaned = raw.strip().replace("～", "-").replace("~", "-").replace("–", "-").replace("—", "-")
    if not cleaned:
        return f"{default_min}-{default_max}", default_min, default_max
    if "-" in cleaned:
        parts = [p.strip() for p in cleaned.split("-", 1)]
        try:
            low, high = int(parts[0]), int(parts[1])
            if low > 0 and high > 0:
                if low > high:
                    low, high = high, low
                return f"{low}-{high}", low, high
        except ValueError:
            pass
        return f"{default_min}-{default_max}", default_min, default_max
    try:
        target = int(cleaned)
        if target > 0:
            margin = max(100, int(round(target * 0.1 / 50.0) * 50))
            low = max(200, target - margin)
            high = target + margin
            return f"{low}-{high}", low, high
    except ValueError:
        pass
    return f"{default_min}-{default_max}", default_min, default_max


def main() -> int:
    home_env = Path.home() / ".baoyu-skills" / ".env"
    cwd_env = Path.cwd() / ".baoyu-skills" / ".env"

    merged: dict[str, str] = dict(DEFAULTS)
    for src in (home_env, cwd_env):
        for k, v in parse_env_file(src).items():
            if v != "" or k in SECRET_KEYS:
                merged[k] = v
    for k in set(DEFAULTS.keys()) | SECRET_KEYS:
        if k in os.environ and os.environ[k] != "":
            merged[k] = os.environ[k]

    image_mode = merged["IMAGE_MODE"]
    cover_strategy = merged["COVER_STRATEGY"]
    max_ai_images = to_int(merged["MAX_AI_IMAGES_PER_ARTICLE"], 1)
    cover_ai_allowed = (
        cover_strategy in ("official-first", "ai-always")
        and image_mode != "official-only"
        and max_ai_images > 0
    )
    word_count_range, min_words, max_words = parse_word_count(merged["ARTICLE_WORD_COUNT"])
    topic_mode = merged["TOPIC_MODE"].strip().lower()
    if topic_mode not in ("radar", "hot"):
        topic_mode = "radar"
    account_stage = merged["TOPIC_ACCOUNT_STAGE"].strip().lower()
    if account_stage not in ("new", "growth"):
        account_stage = "new"

    result = {
        "config_file": str(home_env),
        "config_exists": home_env.exists(),
        "article": {
            "word_count": word_count_range,
            "min_words": min_words,
            "max_words": max_words,
        },
        "topic": {
            "mode": topic_mode,
            "account_stage": account_stage,
        },
        "image": {
            "model": merged["SEEDREAM_IMAGE_MODEL"],
            "base_url": merged["SEEDREAM_BASE_URL"],
            "quality": merged["IMAGE_QUALITY"],
            "mode": image_mode,
            "cover_strategy": cover_strategy,
            "cover_ai_allowed": cover_ai_allowed,
            "body_diagram_strategy": merged["BODY_DIAGRAM_STRATEGY"],
            "max_ai_images_per_article": max_ai_images,
            "visual_style": merged["AI_VISUAL_STYLE"],
            "custom_style_prompt": merged["AI_CUSTOM_STYLE_PROMPT"],
            "ban_cyber_neon_cliche": to_bool(merged["BAN_CYBER_NEON_CLICHE"]),
            "ban_ai_human_portraits": to_bool(merged["BAN_AI_HUMAN_PORTRAITS"]),
            "zero_noise_captions": to_bool(merged["ZERO_NOISE_CAPTIONS"]),
        },
        "wechat": {
            "publish_method": merged["WECHAT_PUBLISH_METHOD"],
            "default_cover": str(Path(merged["WECHAT_DEFAULT_COVER"]).expanduser()),
            "default_author": merged["WECHAT_DEFAULT_AUTHOR"],
        },
        "workspace": str(Path(merged["WECHAT_PIPELINE_WORKSPACE"]).expanduser()),
        "credentials_status": {
            "ark_api_key_configured": bool(merged.get("ARK_API_KEY", "").strip()),
            "wechat_app_id_configured": bool(merged.get("WECHAT_APP_ID", "").strip()),
            "wechat_app_secret_configured": bool(merged.get("WECHAT_APP_SECRET", "").strip()),
        },
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
