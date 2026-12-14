#!/usr/bin/env python3
"""
神话人物表2 · 阵营分类 v3
修正 v2：D|M 归民间，D|H 归道，纯 H 归上古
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

    # faction_all：所有涉及阵营
    all_factions = []
    for c in sources:
        f = SOURCE_MAP.get(c)
        if f and f not in all_factions:
            all_factions.append(f)
    if not all_factions:
        all_factions = ["民间"]

    # ===== 主阵营判定（顺序很重要）=====
    # 1. 强特征
    if has_J:
        return "精怪", all_factions
    if has_Y:
        return "冥", all_factions
    if has_B:
        return "佛", all_factions

    # 2. 上古：纯 H（无 D/M） 或 T创世 或 H 但无 D/M
    if has_H and not has_D and not has_M:
        return "上古", all_factions
    if has_H and has_create and not has_D and not has_M:
        return "上古", all_factions

    # 3. D|M 组合：看 texts / functions 判定
    if has_D and has_M:
        # 文本线索
        if "道" in texts or "列" in texts:
            return "道", all_factions
        if "民" in texts or "岁" in texts:
            return "民间", all_factions
        # 功能线索
        if "修仙" in functions:
            return "道", all_factions
        if "行业" in functions:
            return "民间", all_factions
        # 默认：民间（民间信仰更宽）
        return "民间", all_factions

    # 4. 只有 M
    if has_M:
        return "民间", all_factions

    # 5. 只有 D
    if has_D:
        return "道", all_factions

    # 6. 只有 H
    if has_H:
        return "上古", all_factions

    # 兜底
    return "民间", all_factions


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    if path is None or not path.exists():
        print("❌ 找不到 神话人物表2_final.csv")
        sys.exit(1)

    bak = path.with_suffix(".csv.bak_before_v3")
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