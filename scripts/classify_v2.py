#!/usr/bin/env python3
"""
神话人物表2 · 阵营分类 v2
改进：H（史）不再直接吃掉带 D/M 的条目
- 精怪 / 冥 / 佛：强特征直接定
- 上古：只有 sources 纯 H，或含 T创世 才算
- 其余按 D/M 归类
原地更新 神话人物表2_final.csv
"""
import csv
import shutil
import sys
from collections import Counter
from pathlib import Path

SOURCE_MAP = {
    "B": "佛",
    "D": "道",
    "M": "民间",
    "Y": "冥",
    "H": "上古",
    "J": "精怪",
    "搜": "精怪",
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

    # faction_all：所有涉及阵营
    all_factions = []
    for c in sources:
        f = SOURCE_MAP.get(c)
        if f and f not in all_factions:
            all_factions.append(f)
    if not all_factions:
        all_factions = ["民间"]

    # ========== 主阵营判定 ==========
    has_H = "H" in sources
    has_D = "D" in sources
    has_M = "M" in sources
    has_B = "B" in sources
    has_Y = "Y" in sources
    has_J = "J" in sources or "搜" in sources
    has_create = "T创世" in time_tags

    # 1. 精怪
    if has_J:
        return "精怪", all_factions
    # 2. 冥
    if has_Y:
        return "冥", all_factions
    # 3. 佛
    if has_B:
        return "佛", all_factions
    # 4. 上古：只有 H（无 D/M/B/Y），或 T创世
    if has_H and not (has_D or has_M or has_B or has_Y):
        return "上古", all_factions
    if has_H and has_create:
        return "上古", all_factions
    # 5. 道
    if has_D:
        return "道", all_factions
    # 6. 民间
    if has_M:
        return "民间", all_factions
    # 兜底
    if has_H:
        return "上古", all_factions
    return "民间", all_factions


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    if path is None or not path.exists():
        print("❌ 找不到 神话人物表2_final.csv")
        sys.exit(1)

    bak = path.with_suffix(".csv.bak_classify_v1")
    if not bak.exists():
        shutil.copy(path, bak)
        print(f"备份: {bak}")

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())

    # 保存旧分类，用于对比
    old_counter = Counter(r.get("faction", "") for r in rows)

    if "faction" not in fields:
        fields.append("faction")
    if "faction_all" not in fields:
        fields.append("faction_all")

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
    all_keys = sorted(set(old_counter) | set(counter))
    for k in all_keys:
        o = old_counter.get(k, 0)
        n = counter.get(k, 0)
        d = n - o
        sign = "+" if d > 0 else ""
        print(f"{k:<8} {o:>6} {n:>6} {sign}{d:>7}")

    # 举几个被"改正"的例子
    print("\n改判样本:")
    changed = 0
    for r in rows[:]:
        # 这需要旧数据，跳过
        pass


if __name__ == "__main__":
    main()