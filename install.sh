#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS=(
  "wechat-baoyu-pipeline"
  "baoyu-post-to-wechat"
  "baoyu-cover-image"
  "baoyu-article-illustrator"
  "baoyu-image-gen"
)

TARGET="agents"
CUSTOM_DIR=""
MODE="copy"
WORKSPACE_DIR=""
SKIP_NPM=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Install wechat-baoyu-pipeline into one or more local Agent skill directories.

Options:
  --target <agents|claude|cursor|all>  Target skill root (default: agents -> ~/.agents/skills)
  --dir <path>                         Install into a custom skills directory (overrides --target)
  --mode <copy|link>                   Copy files (default) or symlink to this repo (great for dev)
  --workspace <path>                   Initialize a clean article workspace (non-destructive)
  --skip-npm                           Skip npm install for baoyu-post-to-wechat/scripts
  -h, --help                           Show this help

Examples:
  ./install.sh                                           # Install to ~/.agents/skills (Antigravity/Codex/OpenClaw)
  ./install.sh --target claude                           # Install to ~/.claude/skills (Claude Code)
  ./install.sh --target all --mode link                  # Symlink to both ~/.agents/skills and ~/.claude/skills
  ./install.sh --dir /path/to/my-agent/skills --mode link
  ./install.sh --workspace ~/wechat-gzh-workspace
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    --dir)
      CUSTOM_DIR="${2:-}"
      shift 2
      ;;
    --mode)
      MODE="${2:-}"
      shift 2
      ;;
    --workspace)
      WORKSPACE_DIR="${2:-}"
      shift 2
      ;;
    --skip-npm)
      SKIP_NPM=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ "$MODE" != "copy" && "$MODE" != "link" ]]; then
  echo "Error: --mode must be 'copy' or 'link'" >&2
  exit 1
fi

export PATH="/opt/homebrew/bin:$HOME/.local/bin:$PATH"

TARGET_DIRS=()
if [[ -n "$CUSTOM_DIR" ]]; then
  TARGET_DIRS+=("$CUSTOM_DIR")
else
  case "$TARGET" in
    agents)
      TARGET_DIRS+=("$HOME/.agents/skills")
      ;;
    claude)
      TARGET_DIRS+=("$HOME/.claude/skills")
      ;;
    cursor)
      TARGET_DIRS+=("$HOME/.cursor/skills")
      ;;
    all)
      TARGET_DIRS+=("$HOME/.agents/skills" "$HOME/.claude/skills")
      ;;
    *)
      echo "Error: invalid --target '$TARGET' (expected: agents|claude|cursor|all)" >&2
      exit 1
      ;;
  esac
fi

sync_theme() {
  local post_dir="$1"
  local theme_src="$REPO_DIR/skills/wechat-baoyu-pipeline/themes/afterwork-ai.css"
  for sub in "scripts/node_modules/baoyu-md/dist/themes" "scripts/node_modules/baoyu-md/src/themes"; do
    local dest="$post_dir/$sub"
    if [[ -d "$dest" ]]; then
      cp "$theme_src" "$dest/afterwork-ai.css"
    fi
  done
}

install_deps() {
  local post_dir="$1"
  if [[ "$SKIP_NPM" -eq 1 ]]; then
    echo "[skip] npm install skipped (--skip-npm)"
  else
    echo "[deps] Installing npm dependencies in $post_dir/scripts ..."
    (cd "$post_dir/scripts" && npm install --no-audit --no-fund)
  fi
  sync_theme "$post_dir"
}

if [[ "$MODE" == "link" ]]; then
  install_deps "$REPO_DIR/skills/baoyu-post-to-wechat"
fi

for dest_root in "${TARGET_DIRS[@]}"; do
  mkdir -p "$dest_root"
  echo "[install] Target: $dest_root (mode=$MODE)"
  for s in "${SKILLS[@]}"; do
    src="$REPO_DIR/skills/$s"
    dst="$dest_root/$s"
    if [[ "$MODE" == "link" ]]; then
      rm -rf "$dst"
      ln -s "$src" "$dst"
      echo "  -> linked $s -> $src"
    else
      mkdir -p "$dst"
      rsync -a --delete --exclude='node_modules' --exclude='.DS_Store' "$src/" "$dst/"
      echo "  -> copied $s"
    fi
  done

  if [[ "$MODE" == "copy" ]]; then
    install_deps "$dest_root/baoyu-post-to-wechat"
  fi
done

# Initialize ~/.baoyu-skills configs without overwriting existing user settings
echo "[config] Checking ~/.baoyu-skills/ ..."
mkdir -p "$HOME/.baoyu-skills/default-cover"
if [[ ! -f "$HOME/.baoyu-skills/default-cover/README.txt" ]]; then
  cat > "$HOME/.baoyu-skills/default-cover/README.txt" <<'COVER_EOF'
将你的默认封面图（推荐 2.35:1，如 default.jpg / default.png）放到本目录即可。
wechat-api.ts 推草稿箱时若文章目录未提供 cover.jpg，会自动取本目录下的图片作为默认封面。
COVER_EOF
  echo "  -> created $HOME/.baoyu-skills/default-cover/ (drop default.jpg here)"
fi
for skill_cfg in baoyu-post-to-wechat baoyu-image-gen baoyu-cover-image baoyu-article-illustrator; do
  mkdir -p "$HOME/.baoyu-skills/$skill_cfg"
  cfg_dst="$HOME/.baoyu-skills/$skill_cfg/EXTEND.md"
  if [[ ! -f "$cfg_dst" ]]; then
    cp "$REPO_DIR/templates/baoyu-skills/$skill_cfg/EXTEND.md" "$cfg_dst"
    echo "  -> created $cfg_dst"
  else
    echo "  -> kept existing $cfg_dst"
  fi
done

ENV_DST="$HOME/.baoyu-skills/.env"
if [[ ! -f "$ENV_DST" ]]; then
  cp "$REPO_DIR/.env.example" "$ENV_DST"
  chmod 600 "$ENV_DST"
  echo "  -> created $ENV_DST (chmod 600) — remember to fill ARK_API_KEY"
else
  chmod 600 "$ENV_DST"
  echo "  -> kept existing $ENV_DST"
fi

# Optional workspace initialization
if [[ -n "$WORKSPACE_DIR" ]]; then
  mkdir -p "$WORKSPACE_DIR"/{articles,candidates,topics,radar/weekly}
  if [[ ! -f "$WORKSPACE_DIR/topic_history.json" ]]; then
    cp "$REPO_DIR/templates/workspace/topic_history.json" "$WORKSPACE_DIR/topic_history.json"
  fi
  if [[ ! -f "$WORKSPACE_DIR/topics/backlog.md" ]]; then
    cp "$REPO_DIR/templates/workspace/topics/backlog.md" "$WORKSPACE_DIR/topics/backlog.md"
  fi
  for radar_file in keyword_bank.json traffic_log.csv; do
    if [[ ! -f "$WORKSPACE_DIR/radar/$radar_file" ]]; then
      cp "$REPO_DIR/templates/radar/$radar_file" "$WORKSPACE_DIR/radar/$radar_file"
    fi
  done
  echo "[workspace] Ready at $WORKSPACE_DIR"
fi

echo ""
echo "Done! Next steps:"
echo "  1. Fill your Volcengine Ark key in ~/.baoyu-skills/.env (ARK_API_KEY=...)"
echo "  2. Run self-test: npx -y bun test \"${TARGET_DIRS[0]}/baoyu-image-gen/scripts/providers/seedream.test.ts\""
echo "  3. Ask your Agent: \"用 wechat-baoyu-pipeline 只跑 Step 1-2（TOPIC_MODE 默认 radar：流量优先选题雷达），出 3 个候选\""
