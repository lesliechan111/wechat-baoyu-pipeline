#!/usr/bin/env bun
/**
 * Zero-cost 2x Retina editorial infographic / diagram card renderer using local Chrome Headless.
 * Ideal for flowcharts, model comparisons, cost breakdowns, and architecture cards in WeChat articles.
 *
 * Usage:
 *   npx -y bun render_card.ts --json spec.json --output images/02-flow.jpg
 *   npx -y bun render_card.ts --html custom_card.html --output images/02-flow.jpg --width 1200 --height 675
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import process from "node:process";
import { spawnSync } from "node:child_process";

interface CardItem {
  title: string;
  value?: string;
  subtitle?: string;
  badge?: string;
  points?: string[];
  highlight?: boolean;
}

interface CardSpec {
  layout: "flow" | "compare" | "grid" | "metrics";
  title: string;
  subtitle?: string;
  accent?: string;
  items: CardItem[];
}

function escapeHtml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function findChrome(): string {
  const candidates = [
    process.env.WECHAT_BROWSER_CHROME_PATH,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
  ].filter(Boolean) as string[];
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error("Google Chrome not found. Install Chrome or set WECHAT_BROWSER_CHROME_PATH.");
}

function buildHtmlFromSpec(spec: CardSpec, width: number, height: number): string {
  const accent = spec.accent || "#0F4C81";
  let bodyContent = "";

  if (spec.layout === "flow") {
    const cards = spec.items.map((item, idx) => {
      const arrow = idx < spec.items.length - 1
        ? `<div class="arrow">→</div>`
        : "";
      const pts = (item.points || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");
      return `
        <div class="node ${item.highlight ? "highlight" : ""}">
          ${item.badge ? `<div class="badge">${escapeHtml(item.badge)}</div>` : `<div class="step-num">0${idx + 1}</div>`}
          <div class="node-title">${escapeHtml(item.title)}</div>
          ${item.value ? `<div class="node-value">${escapeHtml(item.value)}</div>` : ""}
          ${item.subtitle ? `<div class="node-sub">${escapeHtml(item.subtitle)}</div>` : ""}
          ${pts ? `<ul class="pts">${pts}</ul>` : ""}
        </div>
        ${arrow}
      `;
    }).join("");
    bodyContent = `<div class="flow-row">${cards}</div>`;
  } else if (spec.layout === "compare") {
    const cols = spec.items.map((item) => {
      const pts = (item.points || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");
      return `
        <div class="col ${item.highlight ? "highlight" : ""}">
          <div class="col-head">
            <div class="node-title">${escapeHtml(item.title)}</div>
            ${item.badge ? `<span class="badge">${escapeHtml(item.badge)}</span>` : ""}
          </div>
          ${item.value ? `<div class="metric-big">${escapeHtml(item.value)}</div>` : ""}
          ${item.subtitle ? `<div class="node-sub">${escapeHtml(item.subtitle)}</div>` : ""}
          ${pts ? `<ul class="pts">${pts}</ul>` : ""}
        </div>
      `;
    }).join("");
    bodyContent = `<div class="compare-grid" style="grid-template-columns: repeat(${Math.max(1, spec.items.length)}, 1fr);">${cols}</div>`;
  } else if (spec.layout === "metrics") {
    const cells = spec.items.map((item) => `
      <div class="metric-card ${item.highlight ? "highlight" : ""}">
        ${item.badge ? `<div class="badge">${escapeHtml(item.badge)}</div>` : ""}
        <div class="metric-big">${escapeHtml(item.value || "")}</div>
        <div class="node-title">${escapeHtml(item.title)}</div>
        ${item.subtitle ? `<div class="node-sub">${escapeHtml(item.subtitle)}</div>` : ""}
      </div>
    `).join("");
    const cols = spec.items.length <= 3 ? spec.items.length : 2;
    bodyContent = `<div class="card-grid" style="grid-template-columns: repeat(${cols}, 1fr);">${cells}</div>`;
  } else {
    const cells = spec.items.map((item) => {
      const pts = (item.points || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");
      return `
        <div class="grid-card ${item.highlight ? "highlight" : ""}">
          <div class="col-head">
            <div class="node-title">${escapeHtml(item.title)}</div>
            ${item.badge ? `<span class="badge">${escapeHtml(item.badge)}</span>` : ""}
          </div>
          ${item.value ? `<div class="node-value">${escapeHtml(item.value)}</div>` : ""}
          ${item.subtitle ? `<div class="node-sub">${escapeHtml(item.subtitle)}</div>` : ""}
          ${pts ? `<ul class="pts">${pts}</ul>` : ""}
        </div>
      `;
    }).join("");
    const cols = spec.items.length === 3 ? 3 : 2;
    bodyContent = `<div class="card-grid" style="grid-template-columns: repeat(${cols}, 1fr);">${cells}</div>`;
  }

  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: ${width}px;
    height: ${height}px;
    overflow: hidden;
    background: #F8F9FA;
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    color: #1A1A1A;
  }
  .canvas {
    width: 100%;
    height: 100%;
    padding: 46px 54px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: linear-gradient(180deg, #FFFFFF 0%, #F6F7F9 100%);
  }
  .header {
    border-left: 5px solid ${accent};
    padding-left: 18px;
    margin-bottom: 24px;
  }
  .title {
    font-size: 32px;
    font-weight: 700;
    letter-spacing: 0.4px;
    line-height: 1.3;
    color: #111827;
  }
  .subtitle {
    margin-top: 8px;
    font-size: 18px;
    color: #525B68;
    line-height: 1.5;
  }
  .body {
    flex: 1;
    display: flex;
    align-items: stretch;
  }
  .flow-row {
    width: 100%;
    display: flex;
    align-items: stretch;
    gap: 14px;
  }
  .arrow {
    display: flex;
    align-items: center;
    font-size: 28px;
    font-weight: 700;
    color: ${accent};
    padding: 0 2px;
  }
  .node, .col, .metric-card, .grid-card {
    flex: 1;
    background: #FFFFFF;
    border: 1.5px solid #E5E7EB;
    border-radius: 14px;
    padding: 24px 24px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    box-shadow: 0 4px 16px rgba(17, 24, 39, 0.04);
  }
  .highlight {
    border-color: ${accent};
    background: #F8FBFF;
    box-shadow: 0 6px 22px rgba(15, 76, 129, 0.09);
  }
  .compare-grid, .card-grid {
    width: 100%;
    display: grid;
    gap: 20px;
  }
  .col-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .step-num {
    font-size: 13px;
    font-weight: 700;
    color: ${accent};
    letter-spacing: 1px;
  }
  .badge {
    display: inline-block;
    align-self: flex-start;
    padding: 3px 10px;
    border-radius: 999px;
    background: #EEF2F6;
    color: #374151;
    font-size: 13px;
    font-weight: 600;
  }
  .highlight .badge {
    background: ${accent};
    color: #FFFFFF;
  }
  .node-title {
    font-size: 21px;
    font-weight: 700;
    color: #111827;
    line-height: 1.35;
  }
  .node-value {
    font-size: 24px;
    font-weight: 700;
    color: ${accent};
  }
  .metric-big {
    font-size: 40px;
    font-weight: 800;
    color: ${accent};
    line-height: 1.15;
    letter-spacing: -0.5px;
  }
  .node-sub {
    font-size: 16px;
    color: #4B5563;
    line-height: 1.6;
  }
  .pts {
    margin-top: 4px;
    padding-left: 18px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    font-size: 15.5px;
    color: #374151;
    line-height: 1.55;
  }
</style>
</head>
<body>
  <div class="canvas">
    <div class="header">
      <div class="title">${escapeHtml(spec.title)}</div>
      ${spec.subtitle ? `<div class="subtitle">${escapeHtml(spec.subtitle)}</div>` : ""}
    </div>
    <div class="body">${bodyContent}</div>
  </div>
</body>
</html>`;
}

function printUsage(): never {
  console.log(`Zero-cost 2x Retina editorial card renderer (local Chrome Headless)

Usage:
  npx -y bun render_card.ts --json spec.json --output images/card.jpg [--width 1200] [--height 675]
  npx -y bun render_card.ts --html card.html --output images/card.jpg [--width 1200] [--height 675]

Layouts for --json: flow | compare | grid | metrics
`);
  process.exit(0);
}

function main(): void {
  const args = process.argv.slice(2);
  if (args.length === 0 || args.includes("--help") || args.includes("-h")) {
    printUsage();
  }

  let jsonPath: string | undefined;
  let htmlPath: string | undefined;
  let outputPath: string | undefined;
  let width = 1200;
  let height = 675;
  let scale = 2;

  for (let i = 0; i < args.length; i++) {
    const arg = args[i]!;
    if (arg === "--json" && args[i + 1]) jsonPath = args[++i];
    else if (arg === "--html" && args[i + 1]) htmlPath = args[++i];
    else if ((arg === "--output" || arg === "-o") && args[i + 1]) outputPath = args[++i];
    else if (arg === "--width" && args[i + 1]) width = parseInt(args[++i]!, 10);
    else if (arg === "--height" && args[i + 1]) height = parseInt(args[++i]!, 10);
    else if (arg === "--scale" && args[i + 1]) scale = parseInt(args[++i]!, 10);
  }

  if (!outputPath || (!jsonPath && !htmlPath)) {
    console.error("Error: --output and either --json or --html are required.");
    process.exit(1);
  }

  const chrome = findChrome();
  const absOutput = path.resolve(outputPath);
  fs.mkdirSync(path.dirname(absOutput), { recursive: true });

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "wechat-card-"));
  try {
    let targetHtml = htmlPath ? path.resolve(htmlPath) : "";
    if (jsonPath) {
      const spec = JSON.parse(fs.readFileSync(path.resolve(jsonPath), "utf-8")) as CardSpec;
      targetHtml = path.join(tmpDir, "card.html");
      fs.writeFileSync(targetHtml, buildHtmlFromSpec(spec, width, height), "utf-8");
    }

    const rawPng = path.join(tmpDir, "shot.png");
    const chromeRes = spawnSync(
      chrome,
      [
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        `--window-size=${width},${height}`,
        `--force-device-scale-factor=${scale}`,
        `--screenshot=${rawPng}`,
        `file://${targetHtml}`,
      ],
      { stdio: "pipe", timeout: 30_000 },
    );

    if (chromeRes.status !== 0 || !fs.existsSync(rawPng)) {
      throw new Error(`Chrome screenshot failed: ${chromeRes.stderr?.toString() || "unknown error"}`);
    }

    const ext = path.extname(absOutput).toLowerCase();
    if (ext === ".jpg" || ext === ".jpeg") {
      const sipsRes = spawnSync(
        "sips",
        ["-s", "format", "jpeg", "-s", "formatOptions", "92", rawPng, "--out", absOutput],
        { stdio: "pipe" },
      );
      if (sipsRes.status !== 0) {
        throw new Error(`sips JPEG conversion failed: ${sipsRes.stderr?.toString()}`);
      }
    } else {
      fs.copyFileSync(rawPng, absOutput);
    }

    const bytes = fs.statSync(absOutput).size;
    console.log(JSON.stringify({
      status: "ok",
      output: absOutput,
      logicalSize: `${width}x${height}`,
      pixelSize: `${width * scale}x${height * scale}`,
      bytes,
      cost: 0,
    }, null, 2));
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
}

main();
