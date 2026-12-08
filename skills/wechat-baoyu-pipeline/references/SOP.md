# 内容流水线 SOP：AI 热点微信公众号文章

工作目录：`$WECHAT_PIPELINE_WORKSPACE`（默认 `~/wechat-gzh-workspace`，可在 `~/.baoyu-skills/.env` 配置）

| 文件 / 目录 | 用途 |
| --- | --- |
| `references/humanizer_rules.md` | 去 AI 味规则（Humanizer-zh v3.0.0 修订版，31 条），Step 5 必读 |
| `references/wechat_article_workflow.md` | 公众号写作工作流规范（硬停点 + 事实红线 + 配图与零杂讯标准），全流程必读 |
| `topic_history.json` | 已写与候选选题主记录，Step 1 查重用 |
| `topics/backlog.md` & `topics/YYYY-MM-DD.md` | 备选池与往日选题记录，同步纳入三处查重 |
| `scripts/render_baoyu_wechat.ts` | 基于 `baoyu-md` 的 `afterwork-ai` 主题微信 HTML 渲染器（全部 CSS 内联、无文末脚注） |
| `articles/YYYY-MM-DD-<slug>/` | 每篇文章的工作目录：`research.md` / `outline.md` / `draft.md` / `clean.md` / `titles.md` / `digest.md` / `cover.jpg` / `images/` / `wechat_ready.html` |
| `candidates/YYYY-MM-DD.md` | 每日定时抓取的 3 个候选选题存档 |
| `references/SOP.md` | 本文件 |

---

## 核心原则（全流程适用）

1. **质量优先，拒绝通稿**：每篇文章必须有明确判断、真实一手信源或可复现操作，不写空泛汇总。
2. **严格事实红线**：绝不编造版本号、发布日期、价格、跑分、引言或实测体验。查不到的事实标明 `【待核实：…】`，并在交付时列出清单请用户确认。
3. **两个必停确认点**：① 大纲与观点对齐后暂停；② 终稿/标题/封面完成后暂停。**未经用户明确同意，不得直接推送公众号草稿箱。**
4. **推送与合规**：支持微信官方草稿箱接口（`wechat-api.ts`，调用 `cgi-bin/draft/add`，脚本内部自行读取 `~/.baoyu-skills/.env`，Agent 不得打印或提交明文密钥）与本地 Chrome 浏览器模式（`wechat-article.ts`）双模式；**只存草稿箱、绝不自动发表**；推送成功后提醒用户手机预览并勾选「AI 生成内容声明」。

---

> **选题模式**：`TOPIC_MODE=radar`（默认）时，Step 1–2 改按 `references/topic-radar/radar.md` 执行（流量优先：搜一搜 > 公域推荐 > AI 热点 > 实操长文）；`TOPIC_MODE=hot` 时按下面原流程。

## Step 1 [抓热点]

- 确认文章类型：**热点解读 / 使用教程 / 工具测评 / 个人观点**（每篇只定一种）。
- 抓取过去 24–48 小时一手信源：官方博客、GitHub Trending、Hacker News、核心科技媒体（The Verge、TechCrunch、36氪、IT之家等）。
- 优先当天的大模型 / 大厂发布 / 重要开源，影响面广、有明确可核对来源的消息。
- 调用 `scripts/check_dedup.py` 对照 `topic_history.json`、`topics/backlog.md` 与 `topics/YYYY-MM-DD.md` 三处查重，剔除已写过的话题（**同题不同角度也算重复，一律换题**）。
- 核实发布时间、版本号、价格、关键指标，附一手来源链接；查不到的事实标明 `【待核实：…】`，不编。
- 把调研事实与信源链接整理写入 `articles/YYYY-MM-DD-<slug>/research.md`。
- 选不到足够热门、来源可靠的信息时，宁可跳过，不编假热点。

## Step 2 [选题]

- 筛选 3 个最有讨论价值的选题，每个给出三件套：
  - 发生了什么（一句话）
  - 一手信源链接
  - 差异化切入判断（别人都在说什么，我换什么角度）
- 每个选题标注文章类型（热点解读 / 使用教程 / 工具测评 / 个人观点）。
- 写入 `candidates/YYYY-MM-DD.md` 后停住等用户挑选；用户选定 1 个主写后，其余 2 个记入 `topic_history.json` 备选池（状态 `candidate`）。

## Step 3 [大纲]（⏸ 必停确认点 ①）

- 确定一句话核心论点 + 2–3 个可选切入角度 + 3–4 个小标题骨架，写入 `outline.md`。
- 按文章类型设计结构：
  - **热点解读**：发生了什么（事实）→ 为什么重要 → 对普通人/从业者的真实影响 → 明确判断与建议
  - **使用教程**：适合谁/解决什么痛点 → 准备工作 → 可执行分步操作 → 常见坑 → 进阶用法
  - **工具测评**：一句话结论 → 定位与边界 → 2–3 个真实场景分析/实测 → 优缺点与同类对比 → 适用人群与价格
  - **个人观点**：鲜明立场 → 论据与案例 → 正面回应反方观点 → 可落地的结论
- 拒绝面面俱到的百科式罗列：每节只回答一个问题，写不下的内容砍掉，不堆。
- 大纲发给用户，询问是否有想加入的个人看法或亲身经历，**等用户确认后再写正文**。

## Step 4 [正文]

- 若工作区存在 `style-guide.md` 或 `examples/` 旧文范例，先阅读参考语感。
- 按确认后的大纲及 `~/.baoyu-skills/.env` 中的 `ARTICLE_WORD_COUNT`（通过 `scripts/read_config.py` 读取，默认 `2000–3500` 字）控制篇幅撰写初稿，存入 `draft.md`，**不加 `#` 一级标题**。
- 短段落适配手机阅读：每段 2–4 行，少用长段。
- 绝不编造数据、跑分或个人经历；没有来源的数字不写，写了的数字必须能在 Step 1 的信源里找到。
- 结构：开头直接给结论（发生了什么 + 为什么值得看），中间 3–4 节展开，结尾一句判断，不做空洞升华。

## Step 5 [去 AI 味]

- 必须重新读取 `references/humanizer_rules.md`（完整 31 条），作为独立编辑逐段清洗 `draft.md`。
- 重点删：铺垫式开头、“不是 X 而是 Y”假对比、强凑三段式、空洞拔高、翻译腔、层叠的「的」、「进行+动词」、伪口语空壳（折腾/盘一盘/捋一捋/说白了/这波稳了）、多余加粗、假互动结尾。
- 标点规范：中文全角标点，英文品牌大小写准确（OpenAI、GitHub、API、token），英文与中文括号间不加空格。
- 保留全部事实与确定程度：不把“可能”改成“确定”，不把计划改成已完成，不删归因和限定；保留 `【待核实：…】`、代码块、行内代码、表格、URL、Markdown 标题层级。
- 清洗后存入 `clean.md`。对照原文逐段核对：有没有新增、遗漏或强化主张。

## Step 6 [标题、摘要与配图]

- 生成 10 个 `≤30` 字的备选标题，要求克制、有信息量，禁用“震惊 / 王炸 / 杀疯了 / 炸裂”这类词，标出 1 个首选，存入 `titles.md`。
- 写 1 条 `≤54` 字的公众号摘要（列表页展示，说清看点，不剧透结论），存入 `digest.md`。
- **封面与正文配图（按统一配置 `~/.baoyu-skills/.env` 执行，Agent 通过 `scripts/read_config.py` 读取）**：
  - 默认模型为 `doubao-seedream-5-0-flash-260915`（在 `.env` 修改 `SEEDREAM_IMAGE_MODEL` / `IMAGE_QUALITY` 即可切换 `5-0-lite` / `5-0-pro-260628` / `4-5-251128` / `ep-*` 及 `normal` / `2k` 画质档位）。
  - 支持 `IMAGE_MODE` 五种模式：`budget-editorial`（默认推荐：官方图优先 + 免费 `render_card.ts` 编辑风信息图 + AI 最多 1 张封面兜底）、`official-only`（零生图成本）、`hybrid-ai`、`full-ai`、`ask`（每次现选）。
  - 支持 `COVER_STRATEGY` 四种策略：`official-first`（官方图优先，无则 AI 兜底）、`official-screenshot-only`（只能用官方页面真实截图/官方原图裁切，严禁 AI 生图；截不到则暂停请人工提供）、`ai-always`、`default-cover-only`（仅复用默认封面目录）。
  - 开启 `BAN_CYBER_NEON_CLICHE=true` 时禁用黑底绿光/发光方块等廉价 AI 模板词；开启 `BAN_AI_HUMAN_PORTRAITS=true` 时绝不用 AI 人物图。
- **零杂讯红线**：无论是真实截图、本地卡片还是 AI 生成图，图内、图下及正文一律不写来源/图源、不写“以上数据来自 XX”、不写免责声明、不写脚注、不写小字说明；Markdown 图片仅写纯净的 `![](images/xxx.jpg)`，文末不加参考链接/脚注区块。

## Step 7 [排版与交付]（⏸ 必停确认点 ②）

- 调用 `scripts/render_baoyu_wechat.ts`（底层为 `baoyu-md` + `afterwork-ai` 主题）把 `clean.md` 转成 `wechat_ready.html`。
- 样式标准：正文 `15px`、行高 `1.75`、字间距 `0.5px`、深灰正文 `#2b2b2b`、段距 `16px`、二级标题 `4px solid #2b2b2b` 左边框、引用块 `#f5f5f5` 浅灰底色、代码块 `#1f1f1f` 深色圆角卡片、关闭文末外链引用（`--no-cite`）。
- 交付给用户：首选标题 + 其余 9 个备选、摘要、`clean.md`、`wechat_ready.html`、`cover.jpg`、`images/`，以及仍存在的 `【待核实：…】` 清单（若有）。
- 交付后把选题写入 `topic_history.json`（状态 `delivered`）。
- **终稿交付后暂停，等用户确认最终标题、封面、是否推草稿箱。未经明确同意，绝不推草稿箱。**

## Step 8 [自动推送到公众号草稿箱]

- 仅在用户明确同意后执行，默认走微信官方草稿箱 API（`wechat-api.ts`，自动上传封面与正文配图并调用 `cgi-bin/draft/add`；无专属 `cover.jpg` 时自动使用 `~/.baoyu-skills/default-cover/` 默认封面图），也可按 `EXTEND.md` 切回本地 Chrome 浏览器模式（`wechat-article.ts`）。**只存草稿、绝不发表**。
- 推送成功后提醒用户手机端预览排版并勾选「AI 生成内容声明」。

---

## 每次开工前检查

1. `topic_history.json`、`topics/backlog.md` 与 `topics/YYYY-MM-DD.md` 已通过 `check_dedup.py` 校验。
2. `references/wechat_article_workflow.md` 已读过，两个必停确认点牢记在心。
3. `references/humanizer_rules.md` 在 Step 5 重新通读，不凭印象清洗。
4. 推草稿箱前可先跑 `--dry-run` 核验所有配图路径与元数据无误。
