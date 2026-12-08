#!/usr/bin/env python3
"""流量复盘：对比 radar / legacy 两套选题流程，并按选题类型汇总。

用法: python3 radar_report.py <traffic_log.csv> [--checkpoint d7]

traffic_log.csv 列（第一行为表头）:
  slug, title, publish_date(YYYY-MM-DD), origin(radar|legacy),
  type(search|recommend|hot|tutorial|hot_search|search_tutorial|recommend_hot),
  target_keyword, score(雷达总分，legacy 留空), checkpoint(d3|d7|d30),
  reads, search, recommend, moments, messages, other   # 各来源阅读数
  completion_rate(0-100, 可空), shares, likes, wows, new_followers, notes
同一篇文章每个检查点一行。只用标准库。
"""
import csv
import sys
from collections import defaultdict

NUM = ["reads", "search", "recommend", "moments", "messages", "other",
       "completion_rate", "shares", "likes", "wows", "new_followers", "score"]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def load(path, checkpoint):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r.get("checkpoint") or "").strip() != checkpoint:
                continue
            for k in NUM:
                r[k] = num(r.get(k))
            rows.append(r)
    return rows


def summarize(rows):
    n = len(rows)
    tot = lambda k: sum(r[k] or 0 for r in rows)
    reads = tot("reads")
    public = tot("search") + tot("recommend")
    cr = [r["completion_rate"] for r in rows if r["completion_rate"] is not None]
    return {
        "篇数": n,
        "平均阅读": reads / n if n else 0,
        "平均搜一搜": tot("search") / n if n else 0,
        "平均推荐": tot("recommend") / n if n else 0,
        "公域占比%": public / reads * 100 if reads else 0,
        "平均完读率%": sum(cr) / len(cr) if cr else None,
        "平均分享": tot("shares") / n if n else 0,
        "平均涨粉": tot("new_followers") / n if n else 0,
    }


def table(title, groups):
    print(f"\n## {title}\n")
    cols = ["篇数", "平均阅读", "平均搜一搜", "平均推荐", "公域占比%", "平均完读率%", "平均分享", "平均涨粉"]
    print("| 分组 | " + " | ".join(cols) + " |")
    print("| :-- |" + " --: |" * len(cols))
    for name, rows in sorted(groups.items()):
        s = summarize(rows)
        cells = ["-" if s[c] is None else (f"{s[c]:.0f}" if c == "篇数" else f"{s[c]:.1f}") for c in cols]
        print(f"| {name} | " + " | ".join(cells) + " |")


def score_check(rows):
    pts = [(r["score"], r["reads"]) for r in rows if r["score"] is not None and r["reads"] is not None]
    print("\n## 评分卡预测力（radar）\n")
    if len(pts) < 5:
        print(f"样本 {len(pts)} 篇，不足 5 篇，暂不计算。")
        return
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    cov = sum((x - mx) * (y - my) for x, y in pts)
    vx = sum((x - mx) ** 2 for x, _ in pts) ** 0.5
    vy = sum((y - my) ** 2 for _, y in pts) ** 0.5
    r = cov / (vx * vy) if vx and vy else 0
    print(f"总分与阅读数的相关系数 r = {r:.2f}（{n} 篇）。r < 0.3 说明评分卡需要调权重。")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    cp = "d7"
    if "--checkpoint" in sys.argv:
        cp = sys.argv[sys.argv.index("--checkpoint") + 1]
    rows = load(path, cp)
    print(f"# 流量复盘（检查点 {cp}，共 {len(rows)} 篇）")
    if not rows:
        print("\n该检查点暂无数据。")
        return
    by_origin, by_type = defaultdict(list), defaultdict(list)
    for r in rows:
        by_origin[r.get("origin") or "unknown"].append(r)
        by_type[r.get("type") or "unknown"].append(r)
    table("新旧流程对比（origin）", by_origin)
    table("按选题类型（type）", by_type)
    score_check([r for r in rows if r.get("origin") == "radar"])
    small = [k for k, v in by_origin.items() if len(v) < 4]
    if small:
        print(f"\n> 注意：{', '.join(small)} 样本少于 4 篇，结论仅供参考。")


if __name__ == "__main__":
    main()
