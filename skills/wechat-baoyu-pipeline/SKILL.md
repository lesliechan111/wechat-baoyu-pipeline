---
name: wechat-baoyu-pipeline
description: 微信公众号 AI 内容生产流水线（宝玉 skills + 火山引擎豆包 Doubao-Seedream-5.0-pro 融合版）。涵盖每日 AI 热点抓取与三处查重、一手信源核实、两处硬停点（大纲与终稿）、31 条深度去 AI 味、官方图优先 + 豆包 5.0 Pro 封面与配图补位、afterwork-ai 排版及本地 Chrome 免 API 推草稿箱（绝不自动发表）。适配 Antigravity、Claude Code、Codex、Cursor、OpenClaw 及接入 DeepSeek/Muse 等模型的本地 Agent。
version: 1.0.0
---

# 微信公众号 AI 内容生产流水线 (`wechat-baoyu-pipeline`)

本 Skill 将高质量 AI 公众号的全部写作红线、去 AI 味规范、双硬停点与零杂讯标准，与按需精简的 4 个 [baoyu-skills](https://github.com/JimLiu/baoyu-skills) 底座技能（`baoyu-post-to-wechat`、`baoyu-cover-image`、`baoyu-article-illustrator`、`baoyu-image-gen`）以及火山引擎方舟 **豆包 `Doubao-Seedream-5.0-pro`** 整合为一套零 Docker、跨 Agent、可移植的本地生产流水线。

## 变量与目录约定

- `{baseDir}`：本 `SKILL.md` 所在目录（例如 `~/.agents/skills/wechat-baoyu-pipeline`）。同级目录存放 4 个底座技能（`baoyu-post-to-wechat`、`baoyu-cover-image`、`baoyu-article-illustrator`、`baoyu-image-gen`）。
- **工作区路径** (`$WORKSPACE`)：读取 `~/.baoyu-skills/.env` 或环境变量 `WECHAT_PIPELINE_WORKSPACE`（未设置时默认 `$HOME/wechat-gzh-workspace`）：
  - `topic_history.json`：已交付与候选选题去重主库
  - `topics/backlog.md` 与 `topics/YYYY-MM-DD.md`：备选池与往日选题记录
  - `candidates/YYYY-MM-DD.md`：每日 3 个候选选题输出
  - `articles/YYYY-MM-DD-<slug>/`：单篇完整产物目录（`research.md`、`outline.md`、`draft.md`、`clean.md`、`titles.md`、`digest.md`、`cover.jpg`、`images/`、`wechat_ready.html`）
- **默认作者**：读取 `~/.baoyu-skills/.env` 的 `WECHAT_DEFAULT_AUTHOR`（或命令行 `--author`）。
- **内置规范（先读再动笔）**：
  - `{baseDir}/references/SOP.md`
  - `{baseDir}/references/wechat_article_workflow.md`
  - `{baseDir}/references/humanizer_rules.md`（Step 5 必须重新通读 31 条，严禁凭印象清洗）
- **内置脚本**：
  - `{baseDir}/scripts/check_dedup.py`：三处选题去重校验（`topic_history.json` + `topics/backlog.md` + `topics/YYYY-MM-DD.md`）
  - `{baseDir}/scripts/finalize_images.py`：基于 macOS `sips` 将官方原图或豆包 PNG 封面精准裁切/转换为 `2.35:1` 的 `cover.jpg` 并核验尺寸
  - `{baseDir}/scripts/render_baoyu_wechat.ts`：调用 `baoyu-post-to-wechat` 内置 `baoyu-md` 引擎，自动同步 `{baseDir}/themes/afterwork-ai.css` 并按 `--no-cite`、保留首个 `<h2>`、零图注规范输出 `wechat_ready.html`
- **底座配置**：
  - 火山引擎生图与微信草稿配置：`~/.baoyu-skills/.env`（`ARK_API_KEY`、`SEEDREAM_IMAGE_MODEL`；若走官方 API 推草稿箱，在此配置 `WECHAT_APP_ID`、`WECHAT_APP_SECRET` 与默认封面目录 `WECHAT_DEFAULT_COVER=~/.baoyu-skills/default-cover`）
  - 微信发布模式：`~/.baoyu-skills/baoyu-post-to-wechat/EXTEND.md`（支持 `default_publish_method: api` 官方草稿箱接口，或 `browser` 本地 Chrome 免密钥模式；**两种模式均只存草稿箱、绝不自动发表**）

---

## 不可妥协的红线

1. **事实红线**：绝不编造版本号、发布日期、价格、跑分、引言或个人实测体验；查不到的事实一律标 `【待核实：具体说明】`，交付时单列清单请用户确认；正文每个数字必须在 `research.md` 的一手信源里有出处。
2. **真实硬停点（严禁假装暂停）**：
   - **⏸ 停点 0（每日选题）**：产出 `candidates/YYYY-MM-DD.md`（3 个候选）后立即结束本轮运行，等用户挑 1 个（可附切入点）。
   - **⏸ 停点 ①（大纲对齐）**：产出 `research.md` 与 `outline.md` 后立即结束本轮运行，等用户确认观点或补充亲身经历，绝不擅自进入正文。
   - **⏸ 停点 ②（终稿交付）**：产出 `clean.md`、`titles.md`、`digest.md`、`cover.jpg`、`images/`、`wechat_ready.html` 后立即结束本轮运行，等用户拍板最终标题、封面及是否推草稿箱。
   - 不得在文案里写一句等待确认却继续把后面步骤一口气跑完。
3. **三处去重红线**：每次选题前必须运行 `{baseDir}/scripts/check_dedup.py` 检查 `topic_history.json`、`topics/backlog.md` 与近期 `topics/YYYY-MM-DD.md`；**同题不同角度也算重复，一律换题**。
4. **图片与零杂讯红线**：
   - 封面 `2.35:1` 存为 `cover.jpg`：优先查官方发布页或同日素材目录有无同话题高清原图可裁切复用；无合适官方图时才调 `baoyu-cover-image` + 豆包 `Doubao-Seedream-5.0-pro`（写实科技杂志风、零文字、零水印、主体居中适配微信 1:1 分享裁切）。
   - 正文配图 `images/`（2–4 张）：官方真实干净截图优先（至少 1–2 张）；缺口部分才调 `baoyu-article-illustrator` + 豆包 `Doubao-Seedream-5.0-pro` 补齐；**绝不用 AI 人物图**；若需图上标字，仅事后叠加已核对的数字。
   - **零杂讯**：图内、图下及正文一律不写来源/图源/“以上数据来自 XX”/免责声明/脚注/小字说明；Markdown 仅写纯净 `![](images/xxx.jpg)`，文末不加参考链接/引用链接区块。
5. **发布与安全红线**：
   - 支持双模式自动推草稿箱（以 `~/.baoyu-skills/baoyu-post-to-wechat/EXTEND.md` 的 `default_publish_method` 为准）：
     - **`api` 模式（默认、推荐）**：**允许且鼓励 Agent 直接调用 `wechat-api.ts` 脚本**走微信官方草稿箱接口（`cgi-bin/draft/add`）。脚本进程内部会自行读取 `~/.baoyu-skills/.env` 中的 `WECHAT_APP_ID` / `WECHAT_APP_SECRET` 并自动查找文章目录 `cover.jpg` 或 `~/.baoyu-skills/default-cover/` 默认封面图；Agent **无需也不得**用 `cat` / `read_file` 读取、打印或向 Git 提交 `.env` 中的明文密钥。
     - **`browser` 模式（免密钥、免 IP 白名单兜底）**：通过本地已登录 Chrome 粘贴正文与正文图并存草稿。
   - **只存草稿、绝不自动发表、绝不动草稿箱里已有草稿**。
   - 推送成功后必须提醒用户：先手机预览排版，并在发表前勾选「AI 生成内容声明」。

---

## 8 步标准流程

### Step 1–2：抓热点与三处查重（每日定时运行到此即停）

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
2. 按选定的文章类型撰写 `outline.md`（一句话核心论点 + 2–3 个切入角度 + 3–4 个小标题骨架）：
   - **热点解读**：发生了什么 → 为什么重要 → 对普通人/从业者的真实影响 → 明确判断与建议
   - **使用教程**：适合谁/解决什么痛点 → 准备工作 → 可执行分步操作 → 常见坑 → 进阶用法
   - **工具测评**：一句话结论 → 定位与边界 → 2–3 个真实场景分析/实测 → 优缺点与同类对比 → 适用人群与价格
   - **个人观点**：鲜明立场 → 论据与案例 → 正面回应反方观点 → 可落地的结论
3. **⏸ 必停确认点 ①**：展示 `outline.md` 并询问是否补充个人看法或亲身经历，**停住等待用户明确确认后才进入 Step 4**。

### Step 4：撰写初稿 (`draft.md`)

- 2000–3500 字，**不加 `#` 一级标题**（直接正文开头 + `##` 二级小标题），2–4 行短段落适配手机阅读。
- 开头直接给结论，结尾一句明确判断，不做空洞升华。
- 所有数据必须可追溯回 `research.md`，查不到的保留 `【待核实：…】`。

### Step 5：31 条深度去 AI 味 (`clean.md`)

- **必须重新读取 `{baseDir}/references/humanizer_rules.md` 全文（31 条）**，以独立编辑视角逐段重写清洗 `draft.md` → `clean.md`。
- 重点剔除：铺垫开头、“不是 X 而是 Y”假对比、强凑三段式、空洞拔高、翻译腔、层叠「的」、「进行+动词」、伪口语空壳（折腾/盘一盘/捋一捋/说白了/这波稳了）、多余加粗、假互动结尾。
- 中文全角标点、英文品牌大小写准确、中英括号间不加空格。
- 清洗后逐段对照 `draft.md` 核对：**事实、数字、`【待核实：…】`、归因与限定词一个不能少、不能改、不能强化**。

### Step 6：标题、摘要与配图（官方图优先 + 豆包 5.0 Pro 补位）

1. **标题与摘要**：
   - `titles.md`：10 个 `≤30` 字备选标题（禁用“震惊/王炸/杀疯了/炸裂”），标明 1 个首选。
   - `digest.md`：1 条 `≤54` 字摘要。
2. **封面 (`cover.jpg`，`2.35:1`)**：
   - 优先查官方高清原图裁切复用：
     ```bash
     python3 "{baseDir}/scripts/finalize_images.py" \
       cover --input /path/to/official_raw.png --output "$ARTICLE_DIR/cover.jpg"
     ```
   - 无合适官方图时，先按 `baoyu-cover-image` 规范将完整提示词写入 `$ARTICLE_DIR/prompts/01-cover-<slug>.md`（写实科技杂志摄影风、主体居中适配微信 1:1 裁切、画面零文字零水印、无写实真人），再调用 `baoyu-image-gen` 走火山引擎豆包 `Doubao-Seedream-5.0-pro` 生图并转为 `cover.jpg`：
     ```bash
     npx -y bun "{baseDir}/../baoyu-image-gen/scripts/main.ts" \
       --provider seedream --ar 2.35:1 \
       --promptfiles "$ARTICLE_DIR/prompts/01-cover-<slug>.md" \
       --image "$ARTICLE_DIR/cover_raw.png"
     python3 "{baseDir}/scripts/finalize_images.py" \
       cover --input "$ARTICLE_DIR/cover_raw.png" --output "$ARTICLE_DIR/cover.jpg"
     ```
3. **正文配图 (`images/`，2–4 张)**：
   - 至少 1–2 张优先使用官方发布页/基准表的干净真实截图（裁掉导航栏、广告与弹窗）。
   - 缺口部分按 `baoyu-article-illustrator` 规范写好 `prompts/NN-*.md`（禁止 AI 人物图、禁止水印与来源小字），调用 `baoyu-image-gen --provider seedream --ar 16:9` 生成至 `images/`。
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
2. 将当前文章写入 `$WORKSPACE/topic_history.json`（状态 `delivered`）。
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
