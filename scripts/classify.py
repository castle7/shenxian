#!/usr/bin/env python3
"""神话人物表2 · 阵营分类（修正版）"""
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

# 民间优先于道
PRIORITY = ["J", "搜", "Y", "B", "H", "M", "D"]


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def classify(sources):
    codes = [c.strip() for c in (sources or "").split("|")
             if c.strip() and c.strip() != "—"]
    all_factions = []
    for c in codes:
        f = SOURCE_MAP.get(c)
        if f and f not in all_factions:
            all_factions.append(f)
    for c in PRIORITY:
        if c in codes:
            return SOURCE_MAP[c], (all_factions or [SOURCE_MAP[c]])
    return "民间", (all_factions or ["民间"])


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    if path is None or not path.exists():
        print("❌ 找不到 神话人物表2_final.csv")
        sys.exit(1)

    bak = path.with_suffix(".csv.bak_classify")
    shutil.copy(path, bak)
    print(f"备份: {bak}")
    print(f"处理: {path.resolve()}")

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())

    if "faction" not in fields:
        fields.append("faction")
    if "faction_all" not in fields:
        fields.append("faction_all")

    counter = Counter()
    for r in rows:
        primary, allf = classify(r.get("sources", ""))
        r["faction"] = primary
        r["faction_all"] = "|".join(allf)
        counter[primary] += 1

    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print(f"\n处理 {len(rows)} 条")
    print("主阵营分布:")
    for k, v in counter.most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()