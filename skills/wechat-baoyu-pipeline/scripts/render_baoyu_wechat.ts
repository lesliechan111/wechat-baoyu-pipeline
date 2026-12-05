#!/usr/bin/env bun
/**
 * Render clean.md to WeChat-ready HTML using baoyu-post-to-wechat's built-in baoyu-md engine
 * with the aligned `afterwork-ai` theme, zero bottom citations, preserved H2 headings,
 * and `data-local-path` attributes for seamless browser draft uploading.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import process from "node:process";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const skillRoot = path.resolve(__dirname, "..");

function readEnvFileValue(key: string): string | undefined {
  const envPath = path.join(os.homedir(), ".baoyu-skills", ".env");
  if (!fs.existsSync(envPath)) return undefined;
  const lines = fs.readFileSync(envPath, "utf-8").split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith("#")) continue;
    const eq = trimmed.indexOf("=");
    if (eq < 0) continue;
    const k = trimmed.slice(0, eq).trim();
    if (k !== key) continue;
    const v = trimmed.slice(eq + 1).trim().replace(/^['"]|['"]$/g, "");
    return v || undefined;
  }
  return undefined;
}

function resolveBaoyuMdDir(): string {
  const candidates = [
    process.env.BAOYU_POST_SKILL_DIR
      ? path.join(process.env.BAOYU_POST_SKILL_DIR, "scripts/node_modules/baoyu-md")
      : "",
    path.resolve(skillRoot, "../baoyu-post-to-wechat/scripts/node_modules/baoyu-md"),
    path.join(os.homedir(), ".agents/skills/baoyu-post-to-wechat/scripts/node_modules/baoyu-md"),
    path.join(os.homedir(), ".claude/skills/baoyu-post-to-wechat/scripts/node_modules/baoyu-md"),
  ].filter(Boolean);

  for (const dir of candidates) {
    if (fs.existsSync(path.join(dir, "dist/index.js"))) {
      return dir;
    }
  }
  throw new Error(
    "baoyu-md not found. Run `./install.sh` or `npm install` inside baoyu-post-to-wechat/scripts/ first.",
  );
}

function syncAfterworkTheme(baoyuMdDir: string): void {
  const sourceTheme = path.join(skillRoot, "themes", "afterwork-ai.css");
  if (!fs.existsSync(sourceTheme)) return;
  const themeContent = fs.readFileSync(sourceTheme, "utf-8");

  for (const sub of ["dist/themes", "src/themes"]) {
    const targetDir = path.join(baoyuMdDir, sub);
    if (!fs.existsSync(targetDir)) continue;
    const targetFile = path.join(targetDir, "afterwork-ai.css");
    if (!fs.existsSync(targetFile) || fs.readFileSync(targetFile, "utf-8") !== themeContent) {
      fs.writeFileSync(targetFile, themeContent, "utf-8");
    }
  }
}

const baoyuMdDir = resolveBaoyuMdDir();
syncAfterworkTheme(baoyuMdDir);
const baoyuMd = await import(path.join(baoyuMdDir, "dist/index.js"));

function printUsage(): never {
  console.log(`Usage:
  npx -y bun render_baoyu_wechat.ts <markdown_file> [options]

Options:
  --output, -o <path>   Output HTML path (default: <dir>/wechat_ready.html)
  --title <text>        Article title metadata
  --author <text>       Article author metadata (default: WECHAT_DEFAULT_AUTHOR env)
  --summary <text>      Article summary metadata
  --theme <name>        Theme name (default: afterwork-ai)
  --help, -h            Show this help
`);
  process.exit(0);
}

function stripFootnotes(markdown: string): string {
  const lines = markdown.split(/\r?\n/);
  const kept: string[] = [];
  let inFence = false;
  for (const line of lines) {
    if (/^\s*```/.test(line)) {
      inFence = !inFence;
      kept.push(line);
      continue;
    }
    if (!inFence && /^\[\^[^\]]+\]:/.test(line)) {
      continue;
    }
    kept.push(inFence ? line : line.replace(/\[\^[^\]]+\]/g, ""));
  }
  return kept.join("\n");
}

function annotateLocalImages(html: string, baseDir: string): { html: string; localImages: number } {
  let localImages = 0;
  const updated = html.replace(/<img\b([^>]*?)\ssrc=(["'])([^"']+)\2([^>]*)>/gi, (full, before, quote, src, after) => {
    if (/^https?:\/\//i.test(src) || /^data:/i.test(src)) {
      return full;
    }
    localImages += 1;
    const absPath = path.isAbsolute(src) ? src : path.resolve(baseDir, src);
    const hasLocalAttr = /\bdata-local-path=/i.test(full);
    const localAttr = hasLocalAttr ? "" : ` data-local-path="${absPath.replace(/"/g, "&quot;")}"`;
    return `<img${before} src=${quote}${src}${quote}${after}${localAttr}>`;
  });
  return { html: updated, localImages };
}

function stripEmptyFigcaptions(html: string): string {
  return html
    .replace(/<figcaption[^>]*>[\s\S]*?<\/figcaption>/gi, "")
    .replace(/<figure[^>]*>\s*(<img\b[^>]*>)\s*<\/figure>/gi, '<p style="font-size:15px;line-height:1.75;letter-spacing:0.5px;color:#2b2b2b;margin:0 0 16px 0;">$1</p>');
}

async function main(): Promise<void> {
  const args = process.argv.slice(2);
  if (args.length === 0 || args.includes("--help") || args.includes("-h")) {
    printUsage();
  }

  let inputPath: string | undefined;
  let outputPath: string | undefined;
  let title: string | undefined;
  let author: string | undefined = process.env.WECHAT_DEFAULT_AUTHOR || readEnvFileValue("WECHAT_DEFAULT_AUTHOR");
  let summary: string | undefined;
  let theme = "afterwork-ai";

  for (let i = 0; i < args.length; i++) {
    const arg = args[i]!;
    if ((arg === "--output" || arg === "-o") && args[i + 1]) outputPath = args[++i];
    else if (arg === "--title" && args[i + 1]) title = args[++i];
    else if (arg === "--author" && args[i + 1]) author = args[++i]!;
    else if (arg === "--summary" && args[i + 1]) summary = args[++i];
    else if (arg === "--theme" && args[i + 1]) theme = args[++i]!;
    else if (!arg.startsWith("-")) inputPath = arg;
  }

  if (!inputPath) {
    console.error("Error: markdown input file is required");
    process.exit(1);
  }
  const absInput = path.resolve(inputPath);
  if (!fs.existsSync(absInput)) {
    console.error(`Error: file not found: ${absInput}`);
    process.exit(1);
  }

  const baseDir = path.dirname(absInput);
  const absOutput = outputPath ? path.resolve(outputPath) : path.join(baseDir, "wechat_ready.html");

  const rawMarkdown = fs.readFileSync(absInput, "utf-8");
  const { frontmatter, body } = baoyuMd.parseFrontmatter(rawMarkdown);
  const cleanedBody = stripFootnotes(body);

  const hasH1 = /^\s*#\s+/m.test(cleanedBody);
  const mergedFrontmatter: Record<string, unknown> = {
    ...frontmatter,
    ...(title ? { title } : {}),
    ...(author ? { author } : {}),
    ...(summary ? { description: summary } : {}),
  };

  const fmLines = Object.entries(mergedFrontmatter)
    .filter(([, v]) => v !== undefined && v !== null && String(v).trim() !== "")
    .map(([k, v]) => `${k}: ${JSON.stringify(String(v))}`);
  const finalMarkdown = fmLines.length > 0
    ? `---\n${fmLines.join("\n")}\n---\n\n${cleanedBody}`
    : cleanedBody;

  const isAfterwork = theme === "afterwork-ai";
  const rendered = await baoyuMd.renderMarkdownDocument(finalMarkdown, {
    citeStatus: false,
    codeTheme: isAfterwork ? "atom-one-dark" : undefined,
    countStatus: false,
    defaultTitle: title || path.basename(absInput, path.extname(absInput)),
    fontFamily: isAfterwork
      ? "-apple-system,BlinkMacSystemFont,'PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif"
      : undefined,
    fontSize: isAfterwork ? "15px" : undefined,
    isMacCodeBlock: false,
    isShowLineNumber: false,
    keepTitle: !hasH1,
    legend: "none",
    primaryColor: isAfterwork ? "#2b2b2b" : undefined,
    theme,
  });

  const noCaptions = stripEmptyFigcaptions(rendered.html);
  const { html: finalHtml, localImages } = annotateLocalImages(noCaptions, baseDir);

  fs.mkdirSync(path.dirname(absOutput), { recursive: true });
  fs.writeFileSync(absOutput, finalHtml, "utf-8");

  const h2Count = (finalHtml.match(/<h2\b/gi) || []).length;
  console.log(JSON.stringify({
    status: "ok",
    engine: "baoyu-md (via baoyu-post-to-wechat)",
    theme,
    citeStatus: false,
    preservedFirstH2: !hasH1,
    h2Count,
    localImages,
    outputPath: absOutput,
    bytes: Buffer.byteLength(finalHtml, "utf-8"),
  }, null, 2));
}

await main().catch((err) => {
  console.error(`Error: ${err instanceof Error ? err.message : String(err)}`);
  process.exit(1);
});
