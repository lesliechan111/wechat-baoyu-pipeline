---
version: 1
default_provider: seedream
# 模型与画质统一由 ~/.baoyu-skills/.env 中的 SEEDREAM_IMAGE_MODEL 与 IMAGE_QUALITY 控制
default_quality: null
default_aspect_ratio: "2.35:1"
default_image_size: null
default_image_api_dialect: null
default_model:
  seedream: null
batch:
  max_workers: 1
  provider_limits:
    seedream:
      concurrency: 1
      start_interval_ms: 3500
---
