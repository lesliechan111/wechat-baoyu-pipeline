---
name: wechat-baoyu-pipeline
description: 微信公众号 AI 内容生产流水线（宝玉 skills + 火山引擎豆包 Seedream 5.0 融合版）。涵盖选题（默认流量优先的选题雷达：搜一搜 > 公域推荐 > AI 热点 > 实操长文，含长尾词库、评分卡与发布后流量复盘；也可切回纯热点模式）与三处查重、一手信源核实、两处硬停点（大纲与终稿）、31 条深度去 AI 味、可配置生图模型（默认 doubao-seedream-5-0-flash-260915）与配图策略（官方图优先 / 免费本地编辑风信息图 / AI 补位）、afterwork-ai 排版及双模式推草稿箱（绝不自动发表）。适配 Antigravity、Claude Code、Codex、Cursor、OpenClaw 及接入 DeepSeek/Muse 等模型的本地 Agent。
version: 1.1.0
---

# 微信公众号 AI 内容生产流水线 (`wechat-baoyu-pipeline`)

本 Skill 将高质量 AI 公众号的全部写作红线、去 AI 味规范、双硬停点与零杂讯标准，与按需精简的 4 个 [baoyu-skills](https://github.com/JimLiu/baoyu-skills) 底座技能（`baoyu-post-to-wechat`、`baoyu-cover-image`、`baoyu-article-illustrator`、`baoyu-image-gen`）以及火山引擎方舟 **豆包 `Doubao-Seedream-5.0-pro`** 整合为一套零 Docker、跨 Agent、可移植的本地生产流水线。

## 变量与目录约定

- `{baseDir}`：本 `SKILL.md` 所在目录（例如 `~/.agents/skills/wechat-baoyu-pipeline`）。同级目录存放 4 个底座技能（`baoyu-post-to-wechat`、`baoyu-cover-image`、`baoyu-article-illustrator`、`baoyu-image-gen`）。
- **工作区路径** (`$WORKSPACE`)：读取 `~/.baoyu-skills/.env` 或环境变量 `WECHAT_PIPELINE_WORKSPACE`（未设置时默认 `$HOME/wechat-gzh-workspace`）：
  - `topic_history.json`：已交付与候选选题去重主库
  - `topics/backlog.md` 与 `topics/YYYY-MM-DD.md`：备选池与往日选题记录
  - `candidates/YYYY-MM-DD.md`：每日 3 个候选选题输出
  - `radar/`：选题雷达数据（`keyword_bank.json` 搜一搜长尾词库、`traffic_log.csv` 发布后流量记录、`weekly/` 周排期；仅 `TOPIC_MODE=radar` 使用）
  - `articles/YYYY-MM-DD-<slug>/`：单篇完整产物目录（`research.md`、`outline.md`、`draft.md`、`clean.md`、`titles.md`、`digest.md`、`cover.jpg`、`images/`、`wechat_ready.html`）
- **默认作者**：读取 `~/.baoyu-skills/.env` 的 `WECHAT_DEFAULT_AUTHOR`（或命令行 `--author`）。
- **内置规范（先读再动笔）**：
  - `{baseDir}/references/SOP.md`
  - `{baseDir}/references/wechat_article_workflow.md`
  - `{baseDir}/references/humanizer_rules.md`（Step 5 必须重新通读 31 条，严禁凭印象清洗）
  - `{baseDir}/references/topic-radar/radar.md`（`topic.mode == "radar"` 时，Step 1–2 与流量复盘必须先读；同目录 `scoring.md`、`positioning.md`、`query_patterns.md`、`seed_keywords.json`）
- **内置脚本**：
  - `{baseDir}/scripts/radar_report.py`：选题雷达流量复盘（对比 `radar` / `legacy` 两种选题模式的公域流量与评分卡预测力）
  - `{baseDir}/scripts/read_config.py`：**安全配置读取器**（从统一配置文件 `~/.baoyu-skills/.env` 读取全部模型、画质、配图策略与发布方式，以 JSON 返回且绝不输出任何密钥明文）
  - `{baseDir}/scripts/check_dedup.py`：三处选题去重校验（`topic_history.json` + `topics/backlog.md` + `topics/YYYY-MM-DD.md`）
  - `{baseDir}/scripts/render_card.ts`：零成本本地 2x Retina 编辑风信息图渲染器（调用本机 Chrome Headless，支持 `flow` / `compare` / `grid` / `metrics` JSON 或自定义 HTML，用于流程图/对比图/数据卡片）
  - `{baseDir}/scripts/finalize_images.py`：基于 macOS `sips` 将官方原图或豆包 PNG 封面精准裁切/转换为 `2.35:1` 的 `cover.jpg` 并核验尺寸
  - `{baseDir}/scripts/render_baoyu_wechat.ts`：调用 `baoyu-post-to-wechat` 内置 `baoyu-md` 引擎，自动同步 `{baseDir}/themes/afterwork-ai.css` 并按 `--no-cite`、保留首个 `<h2>`、零图注规范输出 `wechat_ready.html`
- **统一配置入口（单文件）**：
  - **`~/.baoyu-skills/.env`**（权限 `600`）：所有配置均集中在此一个文件中（含火山引擎 `ARK_API_KEY`、`SEEDREAM_IMAGE_MODEL` 默认 `doubao-seedream-5-0-flash-260915`、`IMAGE_QUALITY`、`IMAGE_MODE`、`COVER_STRATEGY`、`BODY_DIAGRAM_STRATEGY`、`MAX_AI_IMAGES_PER_ARTICLE`、`AI_VISUAL_STYLE`、微信 `WECHAT_PUBLISH_METHOD`、`WECHAT_APP_ID`、`WECHAT_APP_SECRET`、`WECHAT_DEFAULT_COVER`、正文字数 `ARTICLE_WORD_COUNT`、`WECHAT_PIPELINE_WORKSPACE`、`WECHAT_DEFAULT_AUTHOR`）。
  - Agent 读取配置时**必须执行 `python3 "{baseDir}/scripts/read_config.py"`**，不得直接 `cat` 或 `read_file` 查看 `.env` 明文。

---

## 不可妥协的红线

1. **事实红线**：绝不编造版本号、发布日期、价格、跑分、引言或个人实测体验；查不到的事实一律标 `【待核实：具体说明】`，交付时单列清单请用户确认；正文每个数字必须在 `research.md` 的一手信源里有出处。
2. **真实硬停点（严禁假装暂停）**：
   - **⏸ 停点 0（每日选题）**：产出 `candidates/YYYY-MM-DD.md`（3 个候选）后立即结束本轮运行，等用户挑 1 个（可附切入点）。
   - **⏸ 停点 ①（大纲对齐）**：产出 `research.md` 与 `outline.md` 后立即结束本轮运行，等用户确认观点或补充亲身经历，绝不擅自进入正文。
   - **⏸ 停点 ②（终稿交付）**：产出 `clean.md`、`titles.md`、`digest.md`、`cover.jpg`、`images/`、`wechat_ready.html` 后立即结束本轮运行，等用户拍板最终标题、封面及是否推草稿箱。
   - 不得在文案里写一句等待确认却继续把后面步骤一口气跑完。
3. **三处去重红线**：每次选题前必须运行 `{baseDir}/scripts/check_dedup.py` 检查 `topic_history.json`、`topics/backlog.md` 与近期 `topics/YYYY-MM-DD.md`；**同题不同角度也算重复，一律换题**。
4. **可配置配图与零杂讯红线**：
   - 执行 Step 6 前**必须先运行 `python3 "{baseDir}/scripts/read_config.py"` 读取统一配置 `~/.baoyu-skills/.env`**（若 `image.mode == "ask"` 或用户在对话里临时指定了模型/策略，以用户选择为准）。
   - 严格遵守配置中的 `image.model`（默认 `doubao-seedream-5-0-flash-260915`）、`image.quality`（默认 `normal` 1K 微信适配档）、`image.mode`、`image.cover_strategy`、`image.body_diagram_strategy` 与 `image.max_ai_images_per_article`（单篇 AI 生图张数硬上限）。
   - 默认模式 `budget-editorial` 下：官方高清原图/截图优先，正文架构/流程/对比/数据图优先走免费 `{baseDir}/scripts/render_card.ts`（2x 编辑风白底信息图，¥0），AI 生图最多 1 张（仅无官方封面时兜底）。
   - 当 `ban_cyber_neon_cliche: true` 时，AI 提示词禁用“黑底绿光 / 发光方块 / 抽象神经网络节点 / 回路光束 / 全息粒子”等廉价赛博模板词，改用真实物理场景与自然光/室内柔光科技杂志摄影风。
   - 当 `ban_ai_human_portraits: true` 时，绝不使用 AI 真人肖像图。
   - 当 `zero_noise_captions: true` 时，图内、图下及正文一律不写来源/图源/“以上数据来自 XX”/免责声明/脚注/小字说明；Markdown 仅写纯净 `![](images/xxx.jpg)`，文末不加参考链接/引用链接区块。
5. **发布与安全红线**：
   - 支持双模式自动推草稿箱（以 `read_config.py` 读取的 `wechat.publish_method` 为准，配置在 `~/.baoyu-skills/.env` 的 `WECHAT_PUBLISH_METHOD`）：
     - **`api` 模式（默认、推荐）**：**允许且鼓励 Agent 直接调用 `wechat-api.ts` 脚本**走微信官方草稿箱接口（`cgi-bin/draft/add`）。脚本进程内部会自行读取 `~/.baoyu-skills/.env` 中的 `WECHAT_APP_ID` / `WECHAT_APP_SECRET` 并自动查找文章目录 `cover.jpg` 或 `~/.baoyu-skills/default-cover/` 默认封面图；Agent **无需也不得**用 `cat` / `read_file` 读取、打印或向 Git 提交 `.env` 中的明文密钥。
     - **`browser` 模式（免密钥、免 IP 白名单兜底）**：通过本地已登录 Chrome 粘贴正文与正文图并存草稿。
   - **只存草稿、绝不自动发表、绝不动草稿箱里已有草稿**。
   - 推送成功后必须提醒用户：先手机预览排版，并在发表前勾选「AI 生成内容声明」。

---

## 8 步标准流程

### Step 1–2：选题与三处查重（每日定时运行到此即停）

**先运行 `python3 "{baseDir}/scripts/read_config.py"`，按 `topic.mode` 分流：**

- **`radar`（默认）**：完整读取并执行 `{baseDir}/references/topic-radar/radar.md` 的「模式 A：每日选题」，评分权重依 `topic.account_stage`。三路收集（搜索 / 热点 / 推荐）→ 叠加改造 → `check_dedup.py` 查重 → 评分 → Top 3 选题卡写入 `candidates/YYYY-MM-DD.md` → ⏸ 停点 0。用户还可用“采集下拉词 / 周排期 / 复盘流量”触发 radar.md 的模式 D / B / C，这三者都不属于 8 步主流程。
- **`hot`**：执行下面原有的热点流程。

**`hot` 模式流程：**

1. 联网抓取过去 24–48 小时一手信源（官方博客、GitHub Trending、Hacker News、核心科技媒体）。
2. 对每个候选执行确定性查重：
   ```bash
   python3 "{baseDir}/scripts/check_dedup.py" --query "候选主题A" "slug-a"
   ```
   命中重复即换题；缺优质可靠热点宁可少推也不凑数。
3. 选出 3 个候选写入 `$WORKSPACE/candidates/YYYY-MM-DD.md`，每条必须含：**发生了什么（一句话）+ 一手信源链接 + 差异化切入判断 + 文章类型**（热点解读 / 使用教程 / 工具测评 / 个人观点四选一）。
4. **⏸ 立即暂停**，展示 3 个候选请用户挑 1 个。

### Step 3：深度信源核实与大纲（⏸ 必停确认点 ①）

用户挑定 1 个后，把另外 2 个记入 `topic_history.json`（状态 `candidate`），创建 `$WORKSPACE/articles/YYYY-MM-DD-<slug>/`：
1. 逐项核实发布时间、版本号、价格、关键指标与一手链接，写入 `research.md`；查不到的明确标 `【待核实：…】`。
2. 按选定的文章类型撰写 `outline.md`（一句话核心论点 + 2–3 个切入角度 + 3–4 个小标题骨架；`radar` 模式下另附选题卡里的「SEO 要点」，包含目标搜索词与长尾词）：
   - `radar` 模式下，选题卡中带“待核实”的事实与“待验证”的搜索词，须在 `research.md` 中逐项核实或保留 `【待核实：…】`。
   - **热点解读**：发生了什么 → 为什么重要 → 对普通人/从业者的真实影响 → 明确判断与建议
   - **使用教程**：适合谁/解决什么痛点 → 准备工作 → 可执行分步操作 → 常见坑 → 进阶用法
   - **工具测评**：一句话结论 → 定位与边界 → 2–3 个真实场景分析/实测 → 优缺点与同类对比 → 适用人群与价格
   - **个人观点**：鲜明立场 → 论据与案例 → 正面回应反方观点 → 可落地的结论
3. **⏸ 必停确认点 ①**：展示 `outline.md` 并询问是否补充个人看法或亲身经历，**停住等待用户明确确认后才进入 Step 4**。

### Step 4：撰写初稿 (`draft.md`)

- **先运行 `python3 "{baseDir}/scripts/read_config.py"` 读取 `article.word_count`（`min_words`–`max_words`，默认 `2000–3500` 字）**，严格按配置的字数区间控制正文篇幅（按去空白、去图片引用行后的正文总字符数统计）。
- **不加 `#` 一级标题**（直接正文开头 + `##` 二级小标题），2–4 行短段落适配手机阅读。
- 开头直接给结论，结尾一句明确判断，不做空洞升华。
- 所有数据必须可追溯回 `research.md`，查不到的保留 `【待核实：…】`。

### Step 5：31 条深度去 AI 味 (`clean.md`)

- **必须重新读取 `{baseDir}/references/humanizer_rules.md` 全文（31 条）**，以独立编辑视角逐段重写清洗 `draft.md` → `clean.md`。
- 重点剔除：铺垫开头、“不是 X 而是 Y”假对比、强凑三段式、空洞拔高、翻译腔、层叠「的」、「进行+动词」、伪口语空壳（折腾/盘一盘/捋一捋/说白了/这波稳了）、多余加粗、假互动结尾。
- 中文全角标点、英文品牌大小写准确、中英括号间不加空格。
- 清洗后逐段对照 `draft.md` 核对：**事实、数字、`【待核实：…】`、归因与限定词一个不能少、不能改、不能强化**；同时核对字数落在 `article.min_words`–`article.max_words` 区间内（超出则压缩冗余例证，不足则补充已核实的一手细节，绝不注水）。

### Step 6：标题、摘要与配图（读取统一配置 `~/.baoyu-skills/.env` 按用户选择执行）

0. **读取配置**：先运行 `python3 "{baseDir}/scripts/read_config.py"` 获取非密钥配置；若 `image.mode == "ask"`，先向用户确认本次使用的**模型**（默认 `doubao-seedream-5-0-flash-260915`，可选 `5-0-lite` / `5-0-pro-260628` / `4-5-251128` / `ep-*`）与**配图模式**（`budget-editorial` / `official-only` / `hybrid-ai` / `full-ai`）。
1. **标题与摘要**：
   - `titles.md`：10 个 `≤30` 字备选标题（禁用“震惊/王炸/杀疯了/炸裂”），标明 1 个首选。`radar` 模式下：标题须克制但带关键词，选题卡的目标搜索词放在前 10 个字，沿用用户实际搜索的说法（如搜“国内能用吗”就写“国内能用吗”）；至少一半备选标题含目标搜索词。
   - `digest.md`：1 条 `≤54` 字摘要；`radar` 模式下再出现一次目标搜索词。
2. **封面 (`cover.jpg`，`2.35:1`)**——按 `cover_strategy` 与 `cover_ai_allowed` 严格执行：
   - `official-first`（默认）：优先查官方高清原图或干净官方截图裁切复用：
     ```bash
     python3 "{baseDir}/scripts/finalize_images.py" \
       cover --input /path/to/official_raw.png --output "$ARTICLE_DIR/cover.jpg"
     ```
   - `official-screenshot-only`：**只能用官方截图**——必须从一手官方发布页 / 官网 / 博客 / GitHub Release 截取干净真实画面（裁掉浏览器导航栏、弹窗、Cookie 横幅与广告）或使用官方发布页原图，再经 `finalize_images.py cover` 裁切为 `2.35:1` `cover.jpg`；**严禁调用 AI 生图**（即便 `max_ai_images_per_article > 0` 也不得降级调 `baoyu-image-gen`）。若因登录墙或防爬实在截不到清晰官方截图，须在「⏸ 停点 ②」如实说明并暂停等待用户手动提供截图或改选默认封面。
   - `default-cover-only`：直接复用 `~/.baoyu-skills/default-cover/` 默认封面，零 AI 费用。
   - 仅当 `cover_ai_allowed == true`（即 `cover_strategy` 为 `official-first` 且无合适官方图、或 `cover_strategy == ai-always`，且未超 `max_ai_images_per_article`）时，才将完整提示词写入 `$ARTICLE_DIR/prompts/01-cover-<slug>.md`（遵循 `ai_visual_style` 与 `ban_cyber_neon_cliche`），按配置的 `image_model` 与 `image_quality` 调用 `baoyu-image-gen` 生图并转为 `cover.jpg`：
     ```bash
     npx -y bun "{baseDir}/../baoyu-image-gen/scripts/main.ts" \
       --provider seedream --model "<image_model>" --quality "<image_quality>" --ar 2.35:1 \
       --promptfiles "$ARTICLE_DIR/prompts/01-cover-<slug>.md" \
       --image "$ARTICLE_DIR/cover_raw.png"
     python3 "{baseDir}/scripts/finalize_images.py" \
       cover --input "$ARTICLE_DIR/cover_raw.png" --output "$ARTICLE_DIR/cover.jpg"
     ```
3. **正文配图 (`images/`，2–4 张)**——按 `image_mode` 与 `body_diagram_strategy` 执行：
   - 至少 1–2 张优先使用官方发布页/基准表的干净真实截图（裁掉导航栏、广告与弹窗）。
   - **流程图 / 架构图 / 对比图 / 数据卡片（`body_diagram_strategy: local-card` 时，¥0）**：优先写结构化 JSON 或极简浅色编辑风 HTML，调用本地零成本脚本渲染 2x Retina 图片（只填 `research.md` 核实过的事实与数字）：
     ```bash
     npx -y bun "{baseDir}/scripts/render_card.ts" \
       --json "$ARTICLE_DIR/prompts/02-flow.json" \
       --output "$ARTICLE_DIR/images/02-flow.jpg"
     ```
   - 仅当配置允许（`body_diagram_strategy: ai-gen` 或 `image_mode: hybrid-ai | full-ai`）且未超出 `max_ai_images_per_article` 时，再调用 `baoyu-image-gen --provider seedream --model "<image_model>" --quality "<image_quality>" --ar 16:9` 补齐。
   - 在 `clean.md` 对应位置仅插入纯净 `![](images/xxx.jpg)`，不加 alt 说明文字、不加图源注释。

### Step 7：宝玉 `afterwork-ai` 排版与终稿交付（⏸ 必停确认点 ②）

1. 调用封装渲染脚本（底层走 `baoyu-post-to-wechat` 的 `baoyu-md`，强制 `--no-cite`、保留 `<h2>`、`afterwork-ai` 样式）：
   ```bash
   npx -y bun "{baseDir}/scripts/render_baoyu_wechat.ts" \
     "$ARTICLE_DIR/clean.md" \
     --title "<首选标题>" \
     --summary "<摘要>" \
     --output "$ARTICLE_DIR/wechat_ready.html"
   ```
2. 将当前文章写入 `$WORKSPACE/topic_history.json`（状态 `delivered`）；`radar` 模式下加字段 `"origin": "radar"`，`hot` 模式加 `"origin": "legacy"`，供流量复盘分组。
3. **⏸ 必停确认点 ②**：交付首选及 9 个备选标题、摘要、`clean.md`、`wechat_ready.html`、`cover.jpg`、`images/` 及待核实清单，**停住等待用户拍板最终标题、封面和是否推草稿箱**。

### Step 8：自动推送到公众号草稿箱（仅用户明确同意后执行）

- **方式 A：微信官方草稿箱 API（`default_publish_method: api`，全自动传封面 + 正文图 + 摘要）**：
  - 封面按优先级自动解析：`--cover` → frontmatter → 文章目录 `cover.jpg/png` → `WECHAT_DEFAULT_COVER` → `~/.baoyu-skills/default-cover/` 默认图片 → 正文首图。
  - **演练 / 推送前预检（绝不真建草稿）**：
    ```bash
    npx -y bun "{baseDir}/../baoyu-post-to-wechat/scripts/wechat-api.ts" \
      "$ARTICLE_DIR/wechat_ready.html" \
      --title "<最终确认标题>" \
      --summary "<最终确认摘要>" \
      --dry-run
    ```
  - **用户明确同意后推草稿箱**（去掉 `--dry-run`，若文章目录已有 `cover.jpg` 或 `~/.baoyu-skills/default-cover/` 已放默认图则无需手传 `--cover`）：
    ```bash
    npx -y bun "{baseDir}/../baoyu-post-to-wechat/scripts/wechat-api.ts" \
      "$ARTICLE_DIR/wechat_ready.html" \
      --title "<最终确认标题>" \
      --summary "<最终确认摘要>"
    ```
- **方式 B：本地 Chrome 浏览器模式（`default_publish_method: browser`，免密钥、免 IP 白名单）**：
  ```bash
  # 预检
  npx -y bun "{baseDir}/../baoyu-post-to-wechat/scripts/wechat-article.ts" \
    --html "$ARTICLE_DIR/wechat_ready.html" \
    --title "<最终确认标题>" \
    --summary "<最终确认摘要>" \
    --cover "$ARTICLE_DIR/cover.jpg" \
    --dry-run

  # 用户明确同意后去掉 --dry-run 执行
  ```
- 完成后提醒用户：**手机端预览排版，发表前务必勾选「AI 生成内容声明」**。
- `radar` 模式下，同时提醒用户发布后第 3 / 7 / 30 天把后台“流量来源分布”截图发来，用于 radar.md 模式 C 复盘。
