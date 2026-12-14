#!/usr/bin/env python3
"""
神话人物表2 · 阵营分类 v4.1
核心：D|M 组合优先按 functions 分流，不靠生态位
原地更新 神话人物表2_final.csv
"""
import csv
import shutil
import sys
from collections import Counter
from pathlib import Path

SOURCE_MAP = {
    "B": "佛", "D": "道", "M": "民间",
    "Y": "冥", "H": "上古", "J": "精怪", "搜": "精怪",
}


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def split_multi(s):
    return [x.strip() for x in (s or "").split("|")
            if x.strip() and x.strip() != "—"]


def classify(row):
    sources = split_multi(row.get("sources", ""))
    time_tags = split_multi(row.get("time_tags", ""))
    texts = split_multi(row.get("texts", ""))
    functions = split_multi(row.get("functions", ""))

    has_H = "H" in sources
    has_D = "D" in sources
    has_M = "M" in sources
    has_B = "B" in sources
    has_Y = "Y" in sources
    has_J = "J" in sources or "搜" in sources
    has_create = "T创世" in time_tags

    all_factions = []
    for c in sources:
        f = SOURCE_MAP.get(c)
        if f and f not in all_factions:
            all_factions.append(f)
    if not all_factions:
        all_factions = ["民间"]

    # ===== 强特征 =====
    if has_J:
        return "精怪", all_factions
    if has_Y and not has_B:
        return "冥", all_factions
    if has_B and has_Y:
        return "冥", all_factions
    if has_B and not has_M and not has_D:
        return "佛", all_factions

    # ===== 纯 H → 上古 =====
    if has_H and not (has_D or has_M or has_B or has_Y):
        return "上古", all_factions
    if has_H and has_create and not (has_D or has_M):
        return "上古", all_factions

    # ===== D|M 组合：按 texts / functions 分流 =====
    if has_D and has_M:
        # texts 里有"列"（列仙全传）→ 道
        if any("列" in t for t in texts):
            return "道", all_factions
        # texts 里有"民"或"岁" → 民间
        if any("民" in t or "岁" in t for t in texts):
            return "民间", all_factions
        # functions 里有"修仙"或"创世" → 道
        if "修仙" in functions or "创世" in functions:
            return "道", all_factions
        # functions 里有"行业"或"生育"或"婚姻" → 民间
        if any(f in functions for f in ("行业", "生育", "婚姻", "赐福")):
            return "民间", all_factions
        # 默认：民间
        return "民间", all_factions

    # ===== B|M（关帝、观音）→ 民间 =====
    if has_B and has_M:
        return "民间", all_factions

    # ===== 只有 D → 道 =====
    if has_D:
        return "道", all_factions

    # ===== 只有 M → 民间 =====
    if has_M:
        return "民间", all_factions

    # ===== 只有 H → 上古 =====
    if has_H:
        return "上古", all_factions

    return "民间", all_factions


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    if path is None or not path.exists():
        print("❌ 找不到 神话人物表2_final.csv")
        sys.exit(1)

    bak = path.with_suffix(".csv.bak_before_v4")
    if not bak.exists():
        shutil.copy(path, bak)
        print(f"备份: {bak}")

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())

    old_counter = Counter(r.get("faction", "") for r in rows)

    for c in ["faction", "faction_all"]:
        if c not in fields:
            fields.append(c)

    counter = Counter()
    for r in rows:
        primary, allf = classify(r)
        r["faction"] = primary
        r["faction_all"] = "|".join(allf)
        counter[primary] += 1

    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print(f"\n处理 {len(rows)} 条")
    print(f"\n{'阵营':<8} {'旧':>6} {'新':>6} {'变化':>8}")
    print("-" * 32)
    for k in sorted(set(old_counter) | set(counter)):
        o, n = old_counter.get(k, 0), counter.get(k, 0)
        d = n - o
        print(f"{k:<8} {o:>6} {n:>6} {'+' if d > 0 else ''}{d:>7}")


if __name__ == "__main__":
    main()