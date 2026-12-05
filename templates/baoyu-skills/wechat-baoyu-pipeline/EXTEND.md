---
version: 1

# =====================================================================
# wechat-baoyu-pipeline 生图模型与配图规则配置（随时按需修改）
# 优先级：对话临时指定 > 本文件配置 > SKILL.md 默认值
# =====================================================================

# 1. 豆包生图模型选择（直接替换为下列任意值即可切换）
#   - doubao-seedream-5-0-flash-260915  (默认：极速高性价比)
#   - doubao-seedream-5-0-lite          (轻量均衡)
#   - doubao-seedream-5-0-pro-260628    (旗舰高画质)
#   - doubao-seedream-4-5-251128        (4.5 经典版)
#   - ep-xxxxxxxx                       (火山方舟自定义推理接入点)
image_model: doubao-seedream-5-0-flash-260915

# 画质档位：
#   - normal : 1K 微信适配省钱档（封面 1600x680 / 正文 1408x792，清晰够用且省钱更快）
#   - 2k     : 高分辨率档（封面 3008x1280 / 正文 2560x1440）
image_quality: normal

# 2. 整体配图策略模式（单选）
#   - budget-editorial : 默认推荐。官方图优先 + 正文流程/对比/数据图用免费本地卡片(render_card.ts) + AI 最多生 1 张封面兜底
#   - official-only    : 零生图费用。只用官方原图/真实截图 + 免费本地卡片，绝不调 AI 生图
#   - hybrid-ai        : 官方截图 1-2 张 + AI 生图补齐剩余缺口（受 max_ai_images_per_article 控制）
#   - full-ai          : 封面与正文配图均允许 AI 生图
#   - ask              : 每次执行 Step 6 前暂停询问你本次想用的模型与配图模式
image_mode: budget-editorial

# 3. 精细控制开关
# 封面策略：official-first (官方高清原图优先，无合适原图再 AI 兜底) | ai-always (总是 AI 生成) | default-cover-only (直接用 ~/.baoyu-skills/default-cover/ 默认封面)
cover_strategy: official-first

# 正文结构/对比/数据图策略：local-card (免费 2x 本地 HTML 编辑风卡片) | ai-gen (调用 AI 生图) | official-screenshot-only (只截官方页面)
body_diagram_strategy: local-card

# 单篇文章 AI 生图张数硬上限（0 = 完全禁用 AI 生图；设为 1 = 仅允许封面兜底；设为 4 = 允许封面+3张正文）
max_ai_images_per_article: 1

# 4. AI 生图视觉风格与红线开关
# 可选风格：
#   - editorial-photo : 默认，35mm 自然光/室内柔光科技杂志实景摄影风（《Wired》/《彭博商业周刊》质感）
#   - minimal-flat    : 浅色极简扁平插画风（白底/米白底，低饱和配色）
#   - tech-dark       : 深色科技质感
#   - custom          : 按 custom_style_prompt 自定义
ai_visual_style: editorial-photo
custom_style_prompt: ""

# true = 禁用“黑底绿光/发光方块/抽象神经网络节点/全息粒子”等廉价 AI 模板意象
ban_cyber_neon_cliche: true

# true = 绝不使用 AI 真人肖像图
ban_ai_human_portraits: true

# true = 图内、图下及正文零图源/免责声明/脚注杂讯
zero_noise_captions: true
---
