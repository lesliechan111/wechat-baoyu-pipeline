# wechat-baoyu-pipeline

一套轻量、零 Docker、跨 Agent 通用的**微信公众号 AI 内容生产流水线技能集（Agent Skills）**。

将高质量公众号的写作红线、三处选题查重、两处人工硬停点、31 条深度去 AI 味、**可配置生图模型与配图策略**（默认火山引擎豆包 `doubao-seedream-5-0-flash-260915` + 免费本地编辑风信息图）、`afterwork-ai` 微信排版，以及 **双模式自动推草稿箱**，整合成一套开箱即用的标准化技能包。

> 遵循开放 Agent Skills 目录结构：不绑定特定平台或模型，可用于 **Antigravity、Claude Code、Codex、Cursor、OpenClaw**，以及接入 **DeepSeek、Muse** 等任意模型的本地 Agent。

---

## 核心特性

- **零重型基础设施**：无需 Docker / Dify / 数据库，只需本机 Node.js、Python 3 与 Google Chrome。
- **双模式自动推草稿箱（只存草稿，绝不自动发表）**：
  - **微信官方 API 模式（默认，推荐）**：只需在 `~/.baoyu-skills/.env` 填 `WECHAT_APP_ID` / `WECHAT_APP_SECRET`（加好本机 IP 白名单），并在 `~/.baoyu-skills/default-cover/` 放一张默认封面图（或文章目录自带 `cover.jpg`），即可全自动上传封面、正文图并调用 `cgi-bin/draft/add` 存入草稿箱。
  - **本地 Chrome 浏览器模式（免密钥兜底）**：把 `~/.baoyu-skills/baoyu-post-to-wechat/EXTEND.md` 改为 `default_publish_method: browser` 即可免 API 密钥、免 IP 白名单推送。
- **严谨写作与去 AI 味规范**：内置 `SOP.md`、`wechat_article_workflow.md` 与 31 条 `humanizer_rules.md`，严守事实红线（查不到标 `【待核实：…】`）与零杂讯红线（无图源小字、无文末引用链接）。
- **两处真实硬停点**：大纲产出后停、终稿与封面产出后停，杜绝“假装暂停”。
- **单文件统一配置（`~/.baoyu-skills/.env`）**：正文字数（`ARTICLE_WORD_COUNT`，默认 `2000-3500`）、生图模型（默认 `doubao-seedream-5-0-flash-260915`，支持 `5-0-lite` / `5-0-pro-260628` / `4-5-251128` / `ep-*`）、画质档位（`normal` / `2k`）、配图策略（`budget-editorial` / `official-only` / `hybrid-ai` / `full-ai` / `ask`）、单篇 AI 张数上限、公众号推送模式（`api` / `browser`）与密钥全部收口在 `~/.baoyu-skills/.env` 一个文件内，附完整中文说明，改完立即生效。
- **兼顾成本与质感**：内置零成本本地 Chrome 编辑风信息图渲染器 `render_card.ts`（¥0）与 429 指数退避限流保护；Agent 通过 `read_config.py` 读取非密钥配置，绝不暴露密钥明文。
- **开箱可验证**：内置三处去重脚本、豆包单元测试、以及 `wechat-article.ts --dry-run` 预检开关（演练不创建测试草稿）。

---

## 整体流程

```mermaid
flowchart TD
    T0["每日定时 / 手动触发"] --> S1["Step 1-2: 抓一手 AI 热点 + 三处查重"]
    S1 --> P0["⏸ 停点 0: 输出 3 个候选，等人工选 1 题"]
    P0 --> S3["Step 3: 深度信源核实 research.md + 大纲 outline.md"]
    S3 --> P1["⏸ 停点 1: 核心观点与大纲确认"]
    P1 --> S4["Step 4: 撰写初稿 draft.md (按 ARTICLE_WORD_COUNT 控制字数, 无 H1)"]
    S4 --> S5["Step 5: 重读 31 条 humanizer_rules.md 清洗 -> clean.md"]
    S5 --> S6["Step 6: 10 标题 + 摘要 + 官方图优先 / 豆包 5.0 Pro 封面与插图"]
    S6 --> S7["Step 7: baoyu-md (afterwork-ai 主题, --no-cite) -> wechat_ready.html"]
    S7 --> P2["⏸ 停点 2: 终稿、标题与封面拍板"]
    P2 --> S8["Step 8: 本地 Chrome 推草稿箱 (只存草稿不群发)"]
```

---

## 选题雷达（流量优先选题，v1.1 新增）

`TOPIC_MODE=radar`（默认）时，Step 1–2 由「流量选题雷达」接管：**先判断一篇文章的流量从哪来，再决定写什么**，优先级为 **搜一搜 > 公域推荐 > AI 热点 > 实操长文**。`TOPIC_MODE=hot` 则回到原来的热点优先流程。Step 3–8 完全不变。

- **评分卡**：搜索需求 / 竞争缺口 / 推荐潜力 / 时效 / 差异化 / 账号匹配 六项加权，<70 分淘汰；`TOPIC_ACCOUNT_STAGE=new`（零粉新号）与 `growth` 两套权重，见 `references/topic-radar/scoring.md`。
- **搜一搜长尾词库**：微信搜一搜没有公开接口，也不绕过反爬，所以由你在手机上输入种子词、把下拉联想截图交给 Agent，沉淀进 `$WORKSPACE/radar/keyword_bank.json`。
- **四种用法**（见 `references/topic-radar/radar.md`）：每日选题卡（停点 0）、周排期、发布后流量复盘、下拉词采集。
- **新旧对比**：`traffic_log.csv` 的 `origin` 区分 `radar` / `legacy`，运行 `python3 skills/wechat-baoyu-pipeline/scripts/radar_report.py $WORKSPACE/radar/traffic_log.csv` 对比两种选题方式的搜一搜 / 推荐流量与公域占比。
- **触发口令**：`雷达选题`、`采集下拉词`、`周排期`、`复盘流量`。

---

## 仓库目录结构

```text
wechat-baoyu-pipeline/
├── README.md                                    # 本使用说明
├── install.sh                                   # 多 Agent 一键安装 / 软链接脚本
├── .env.example                                 # 火山方舟与工作区配置模板（不含密钥）
├── .gitignore                                   # 严格排除密钥、依赖与运行产物
├── LICENSE / THIRD_PARTY_NOTICES.md             # MIT 许可与上游开源致谢
├── templates/
│   ├── baoyu-skills/                            # 各底座技能 EXTEND.md 默认偏好模板
│   ├── radar/                                   # 选题雷达数据模板（keyword_bank.json / traffic_log.csv）
│   └── workspace/                               # 干净工作区模板（topic_history.json / backlog.md）
└── skills/
    ├── wechat-baoyu-pipeline/                   # ★ 主控技能（含 SOP / 31 条去 AI 味 / 主题 / 脚本）
    │   ├── SKILL.md
    │   ├── references/                          # SOP.md / humanizer_rules.md / wechat_article_workflow.md
    │   │   └── topic-radar/                     # 选题雷达：radar.md / scoring.md / positioning.md / query_patterns.md / seed_keywords.json
    │   ├── themes/afterwork-ai.css              # 微信排版样式主题
    │   └── scripts/                             # read_config.py / check_dedup.py / radar_report.py / render_card.ts / finalize_images.py / render_baoyu_wechat.ts
    ├── baoyu-post-to-wechat/                    # 排版引擎 + 官方 API / 本地 Chrome 双模式推草稿箱
    ├── baoyu-cover-image/                       # 2.35:1 封面生成规范
    ├── baoyu-article-illustrator/               # 正文配图补位规范
    └── baoyu-image-gen/                         # 生图执行器（适配豆包 5.0 Flash/Lite/Pro + 429 退避）
```

---

## 快速开始

### 1. 前置环境（macOS 推荐）

- **Node.js**（带 `npx`，脚本会自动通过 `npx -y bun` 运行，或安装 `bun` 提速）
- **Python 3**（标准库即可，封面裁切调用 macOS 原生 `sips`，无需额外装 Pillow）
- **Google Chrome**（本地已登录微信公众号后台 `https://mp.weixin.qq.com/`）

### 2. 一键安装

```bash
git clone https://github.com/lesliechan111/wechat-baoyu-pipeline.git
cd wechat-baoyu-pipeline

# 默认安装到 ~/.agents/skills（Antigravity / Codex / OpenClaw 直接识别）
./install.sh --workspace ~/wechat-gzh-workspace
```

> **开发 / 随改随生效模式**：加上 `--mode link` 会以软链接挂载本仓库的 `skills/*`，以后 `git pull` 或修改规范自动同步到所有已连接的 Agent：
> ```bash
> ./install.sh --target all --mode link --workspace ~/wechat-gzh-workspace
> ```

### 3. 统一配置入口：只改 `~/.baoyu-skills/.env` 一个文件

安装脚本会自动生成带完整中文注释的 `~/.baoyu-skills/.env`（权限 `600`）与默认封面目录 `~/.baoyu-skills/default-cover/`。**生图模型、画质档位、配图策略、公众号 API/浏览器模式与密钥全部集中在 `~/.baoyu-skills/.env` 这一个文件里，不用去翻多个 `EXTEND.md`：**

```dotenv
# 1. 火山引擎豆包生图
ARK_API_KEY=你的火山方舟_API_KEY
SEEDREAM_IMAGE_MODEL=doubao-seedream-5-0-flash-260915 # 可选 5-0-lite / 5-0-pro-260628 / 4-5-251128 / ep-xxxxxxxx
SEEDREAM_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
IMAGE_QUALITY=normal                                  # normal(1K省钱档) | 2k(高分辨率)

# 2. 配图规则与成本控制
IMAGE_MODE=budget-editorial                           # budget-editorial | official-only | hybrid-ai | full-ai | ask
COVER_STRATEGY=official-first                         # official-first | official-screenshot-only | ai-always | default-cover-only
BODY_DIAGRAM_STRATEGY=local-card                      # local-card(免费信息图) | ai-gen | official-screenshot-only
MAX_AI_IMAGES_PER_ARTICLE=1                           # 单篇 AI 生图张数上限（0 = 零 AI 费用）
AI_VISUAL_STYLE=editorial-photo                       # editorial-photo | minimal-flat | tech-dark | custom
BAN_CYBER_NEON_CLICHE=true                            # 禁用廉价黑底绿光/发光方块模板词
BAN_AI_HUMAN_PORTRAITS=true                           # 禁用 AI 真人肖像图
ZERO_NOISE_CAPTIONS=true                              # 图内图下零杂讯

# 3. 微信公众号草稿箱推送
WECHAT_PUBLISH_METHOD=api                             # api(官方草稿接口) | browser(本地 Chrome 免密钥)
WECHAT_APP_ID=你的公众号_AppID
WECHAT_APP_SECRET=你的公众号_AppSecret
WECHAT_DEFAULT_COVER=~/.baoyu-skills/default-cover

# 4. 写作字数、工作区与默认作者
ARTICLE_WORD_COUNT=2000-3500                          # 正文字数（支持区间如 1200-1800 或单数字如 1500）
WECHAT_PIPELINE_WORKSPACE=~/wechat-gzh-workspace
WECHAT_DEFAULT_AUTHOR=你的署名
```

把一张默认封面图（如 `default.jpg`，推荐 `2.35:1`）放进 `~/.baoyu-skills/default-cover/` 即可自动兜底；完整参数说明见 [.env.example](.env.example)。

| 关键配置项 | 默认值 | 可选值与作用 |
| :--- | :--- | :--- |
| `SEEDREAM_IMAGE_MODEL` | `doubao-seedream-5-0-flash-260915` | `5-0-flash-260915`（极速省钱）/ `5-0-lite` / `5-0-pro-260628`（旗舰）/ `4-5-251128` / `ep-*` |
| `IMAGE_QUALITY` | `normal` | `normal`（1K 微信适配：`1600x680` / `1408x792`）/ `2k`（`3008x1280` / `2560x1440`） |
| `IMAGE_MODE` | `budget-editorial` | `budget-editorial`（官方图 + 免费卡片 + AI 最多 1 张）/ `official-only`（¥0）/ `hybrid-ai` / `full-ai` / `ask`（每次现问） |
| `COVER_STRATEGY` | `official-first` | `official-first`（官方图优先，无则 AI 兜底）/ `official-screenshot-only`（只能用官方截图/原图，严禁 AI 生图）/ `ai-always` / `default-cover-only` |
| `BODY_DIAGRAM_STRATEGY` | `local-card` | `local-card`（免费本地 `render_card.ts` 编辑风卡片）/ `ai-gen` / `official-screenshot-only` |
| `MAX_AI_IMAGES_PER_ARTICLE` | `1` | 单篇 AI 生图张数硬上限（`0` = 完全禁用 AI 生图） |
| `WECHAT_PUBLISH_METHOD` | `api` | `api`（官方草稿接口，需 IP 白名单）/ `browser`（本地 Chrome 免密钥） |
| `ARTICLE_WORD_COUNT` | `2000-3500` | 正文字数控制：支持区间（如 `800-1200`、`1200-1800`、`3500-5000`）或单数字（如 `1500`，自动按 ±10% 区间控制） |

> **安全提醒**：`~/.baoyu-skills/.env` 位于本机用户目录且权限为 `600`，绝不要提交到 GitHub；Agent 通过 `python3 ~/.agents/skills/wechat-baoyu-pipeline/scripts/read_config.py` 安全读取非密钥配置。

---

## 多 Agent 接入指南（DeepSeek / Muse / Claude Code / Cursor 等）

只要目标 Agent 具备 **① 联网检索、② 读写本地文件、③ 执行本地 Shell 命令** 三项能力，即可完整复用整套技能：

| Agent / 运行环境 | 接入方式 |
| :--- | :--- |
| **Antigravity / Codex / OpenClaw** | 执行 `./install.sh`（默认写入 `~/.agents/skills/`，自动发现）。 |
| **Claude Code** | 执行 `./install.sh --target claude`（写入 `~/.claude/skills/`）。 |
| **Cursor** | 执行 `./install.sh --target cursor`（或 `--dir <项目>/.cursor/skills`）。 |
| **DeepSeek / Muse / 自定义本地 Agent** | 执行 `./install.sh --dir <该 Agent 的 skills 目录>`；若框架不支持自动发现 Skills，直接让 Agent 在开场读取 `skills/wechat-baoyu-pipeline/SKILL.md` 并调用本地脚本即可。 |
| **纯云端网页对话（无本机 Shell）** | 将 `references/SOP.md` + `references/humanizer_rules.md` 喂给 DeepSeek / Muse 完成前半程（选题、大纲、正文、去 AI 味、标题与生图提示词），再在本机终端跑下方脚本出图、排版与推草稿箱。 |

### 推荐的三段式触发口令（换任意大模型都稳不跑飞）

1. **每日选题（停点 0）**：
   > 用 `wechat-baoyu-pipeline` 只执行 Step 1–2：按 `TOPIC_MODE` 选题（`radar` 为流量优先选题雷达，`hot` 为抓过去 24–48 小时 AI 热点），跑 `check_dedup.py` 查重后输出 3 个候选存入 `candidates/YYYY-MM-DD.md` 就停。
2. **调研与大纲（停点 ①）**：
   > 选第 2 个选题，只执行 Step 3 写出 `research.md` 和 `outline.md`，停下来等我确认大纲。
3. **正文、去 AI 味、配图与排版（停点 ②）**：
   > 大纲确认，继续执行 Step 4–7 产出终稿、配图和 `wechat_ready.html`，不要推草稿箱，等我最终拍板。
4. **推草稿箱（人工点头后）**：
   > 确认选用第 1 个标题和当前封面，先跑 `--dry-run` 校验无误后，再走本地 Chrome 浏览器模式推到草稿箱（只存草稿，绝不发表）。

---

## 独立脚本与校验命令速查

```bash
# 1. 豆包 Seedream 5.0 Pro 单元测试
npx -y bun test ~/.agents/skills/baoyu-image-gen/scripts/providers/seedream.test.ts

# 2. 三处选题去重校验（--strict 命中重复返回退出码 2）
python3 ~/.agents/skills/wechat-baoyu-pipeline/scripts/check_dedup.py \
  --query "MiniMax M4" "你的候选选题"

# 3. 豆包生图（默认 doubao-seedream-5-0-flash-260915 + normal 省钱档，可随时 --model / --quality 覆盖）
npx -y bun ~/.agents/skills/baoyu-image-gen/scripts/main.ts \
  --provider seedream --model doubao-seedream-5-0-flash-260915 --quality normal --ar 2.35:1 \
  --promptfiles prompts/01-cover.md \
  --image cover_raw.png
python3 ~/.agents/skills/wechat-baoyu-pipeline/scripts/finalize_images.py \
  cover --input cover_raw.png --output cover.jpg

# 3.5. 零成本本地编辑风信息图渲染（¥0，支持 flow / compare / grid / metrics）
npx -y bun ~/.agents/skills/wechat-baoyu-pipeline/scripts/render_card.ts \
  --json prompts/02-flow.json --output images/02-flow.jpg

# 4. 渲染 afterwork-ai 主题微信 HTML（自动无脚注、保留首节 H2）
npx -y bun ~/.agents/skills/wechat-baoyu-pipeline/scripts/render_baoyu_wechat.ts \
  clean.md --title "文章标题" --summary "文章摘要" --output wechat_ready.html

# 5. 微信官方 API 推草稿箱预检（自动识别 cover.jpg 或 ~/.baoyu-skills/default-cover/，绝不真建草稿）
npx -y bun ~/.agents/skills/baoyu-post-to-wechat/scripts/wechat-api.ts \
  wechat_ready.html --title "文章标题" --summary "文章摘要" --dry-run

# 确认无误后去掉 --dry-run 真正推送到公众号草稿箱（只存草稿不群发）
npx -y bun ~/.agents/skills/baoyu-post-to-wechat/scripts/wechat-api.ts \
  wechat_ready.html --title "文章标题" --summary "文章摘要"

# 6. （可选）本地 Chrome 浏览器模式环境体检与预检
npx -y bun ~/.agents/skills/baoyu-post-to-wechat/scripts/check-permissions.ts
npx -y bun ~/.agents/skills/baoyu-post-to-wechat/scripts/wechat-article.ts \
  --html wechat_ready.html --title "文章标题" --summary "文章摘要" --cover cover.jpg --dry-run
```

> 若 macOS 提示 `Accessibility (System Events)` 未授权，可在「系统设置 → 隐私与安全性 → 辅助功能」勾选当前终端应用。

---

## 相比上游 `baoyu-skills` 的 4 项定制增强

1. **豆包全系型号、`normal/2k` 像素映射与 429 退避**（`baoyu-image-gen/scripts/providers/seedream.ts` + `main.ts`）：默认切换为高性价比 `doubao-seedream-5-0-flash-260915`，同时支持 `5-0-lite` / `5-0-pro-*` / `4-5-*` 与方舟 `ep-*` 接入点；自动按 `normal`（`1600x680` / `1408x792`）或 `2k`（`3008x1280` / `2560x1440`）映射画幅，内置串行限速与 429 指数退避重试。
2. **`afterwork-ai` 主题与首节 `<h2>` 防误删**（`themes/afterwork-ai.css` + `md-to-wechat.ts` + `render_baoyu_wechat.ts`）：无 `#` 一级标题时不误删第一节 `<h2>`，并强制关闭文末外链引用与图注。
3. **HTML 模式本地图片自动解析**（`wechat-article.ts`）：直接传入 `--html wechat_ready.html` 时也能自动解析相对路径 `<img src="images/...">` 并通过占位符上传。
4. **API 默认封面目录兜底与双模式 `--dry-run` 预检**（`wechat-api.ts` + `wechat-article.ts`）：`wechat-api.ts` 支持自动查找文章目录 `cover.jpg`、`WECHAT_DEFAULT_COVER` 及 `~/.baoyu-skills/default-cover/` 下的默认封面图；双模式均支持 `--dry-run` 预检不建草稿。

---

## 致谢与许可

- 本仓库采用 **MIT License** 开源（详见 [LICENSE](LICENSE)）。
- 底层发文、封面、插图与生图模块改编自 [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills)（MIT License，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)）。
- 去 AI 味规则基于 `Humanizer-zh v3.0.0` 修订整理。
