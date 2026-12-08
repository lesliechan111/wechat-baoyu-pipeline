# 高质量 AI 公众号写作与发布工作流规范

工作目录由环境变量 `WECHAT_PIPELINE_WORKSPACE` 指定（默认 `~/wechat-gzh-workspace`）。

## 核心原则

1. **质量优先，拒绝通稿**：每篇文章必须有明确判断、真实一手信源或可复现操作，不写空泛汇总。
2. **严格事实红线**：绝不编造版本号、发布日期、价格、跑分、引言或实测体验。查不到的事实标明 `【待核实：…】`，并在交付和推草稿箱前提示用户确认。
3. **两个必停确认点**：① 大纲与观点对齐后暂停；② 终稿/标题/封面完成后暂停。**未经用户明确同意，不得直接推送公众号草稿箱**。
4. **安全与合规**：Agent 禁止读取、打印或提交 `~/.baoyu-skills/.env` 中的 `WECHAT_APP_SECRET` 明文；**允许直接执行 `wechat-api.ts` 调用微信官方草稿箱接口（`cgi-bin/draft/add`，脚本内部自动加载环境变量）**，也支持本地 Chrome 浏览器模式（`wechat-article.ts`）；只推草稿箱、绝不自动发表；发布前提醒用户勾选「AI 生成内容声明」。

## 关键执行细则

### 一、文章四类结构骨架
- **正文篇幅控制**：动笔前通过 `scripts/read_config.py` 读取 `~/.baoyu-skills/.env` 中的 `ARTICLE_WORD_COUNT`（默认 `2000-3500`，支持区间或单数字），清洗后同样校验字数落在该区间内且不注水。
- **热点解读**：发生了什么（事实）→ 为什么重要 → 对普通人/从业者的真实影响 → 明确判断与建议
- **使用教程**：适合谁/解决什么痛点 → 准备工作 → 可执行分步操作 → 常见坑 → 进阶用法
- **工具测评**：一句话结论 → 定位与边界 → 2–3 个真实场景分析/实测 → 优缺点与同类对比 → 适用人群与价格
- **个人观点**：鲜明立场 → 论据与案例 → 正面回应反方观点 → 可落地的结论

### 二、深度去 AI 味（「先写后检」）
- 动笔清洗前必须重新读取 `references/humanizer_rules.md`（完整 31 条）。
- 清除：铺垫式开头、模板化「不是 X 而是 Y」、空泛大词与意义拔高、翻译腔、层叠的「的」、「进行+动词」、伪口语空壳（折腾/盘一盘/捋一捋/说白了/这波稳了）、多余加粗和假互动结尾。
- 保留：所有事实、不确定限定词、作者真实观点、`【待核实：…】`、代码块、行内代码、表格、URL、Markdown 标题层级。
- 标点规范：中文全角标点，英文品牌大小写准确（OpenAI、GitHub、API、token），英文与中文括号间不加空格。

### 三、可配置配图与零杂讯红线
- **统一由 `~/.baoyu-skills/.env` 控制（Agent 通过 `scripts/read_config.py` 安全读取）**：默认 `SEEDREAM_IMAGE_MODEL=doubao-seedream-5-0-flash-260915`、`IMAGE_QUALITY=normal`（1K 微信适配省钱档），可随时在 `.env` 切换 `5-0-lite` / `5-0-pro-260628` / `4-5-251128` / `ep-*`，并自由选择 `IMAGE_MODE`（`budget-editorial` / `official-only` / `hybrid-ai` / `full-ai` / `ask`）与 `MAX_AI_IMAGES_PER_ARTICLE` 张数上限。
- **正文结构/对比/数据图**：默认走 `scripts/render_card.ts` 本地免费渲染 2x 编辑风浅色信息图，避免花钱用 AI 画抽象发光块。
- **零杂讯红线**：图内、图下及正文一律不写来源/图源、不写“以上数据来自 XX”、不写免责声明、不写脚注、不写小字说明；Markdown 图片仅写纯净 `![](images/xxx.jpg)`，文末不加参考链接/引用链接区块。

### 四、排版与草稿箱推送
- 使用 `scripts/render_baoyu_wechat.ts` 驱动 `baoyu-md`（`afterwork-ai` 主题、`--no-cite`、保留首个 `<h2>`、内联全部 CSS）输出 `wechat_ready.html`。
- 推送前先以 `--dry-run` 校验标题、摘要、封面（自动支持文章目录 `cover.jpg` 及 `~/.baoyu-skills/default-cover/` 默认封面）与所有正文配图路径；用户明确同意后再去掉 `--dry-run`，调用 `wechat-api.ts`（官方草稿箱 API）或 `wechat-article.ts`（本地 Chrome）存入草稿箱。
