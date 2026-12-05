---
version: 1
default_provider: seedream
default_quality: 2k
default_aspect_ratio: "2.35:1"
default_image_size: null
default_image_api_dialect: null
default_model:
  seedream: "doubao-seedream-5-0-pro-260628"
batch:
  max_workers: 1
  provider_limits:
    seedream:
      concurrency: 1
      start_interval_ms: 3500
---
