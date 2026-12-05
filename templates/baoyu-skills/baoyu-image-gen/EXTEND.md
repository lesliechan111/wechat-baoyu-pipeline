---
version: 1
default_provider: seedream
# 画质档位：normal (1K 微信适配省钱：2.35:1=1600x680 / 16:9=1408x792) | 2k (高分辨率：3008x1280 / 2560x1440)
default_quality: normal
default_aspect_ratio: "2.35:1"
default_image_size: null
default_image_api_dialect: null
default_model:
  # 豆包可选模型（直接替换即可切换）：
  #   - "doubao-seedream-5-0-flash-260915"  (默认：极速高性价比)
  #   - "doubao-seedream-5-0-lite"          (轻量均衡)
  #   - "doubao-seedream-5-0-pro-260628"    (旗舰高画质)
  #   - "doubao-seedream-4-5-251128"        (4.5 经典版)
  #   - "ep-xxxxxxxx"                       (方舟自定义推理接入点)
  seedream: "doubao-seedream-5-0-flash-260915"
batch:
  max_workers: 1
  provider_limits:
    seedream:
      concurrency: 1
      start_interval_ms: 3500
---
