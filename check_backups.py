import csv
from collections import Counter
from pathlib import Path

for p in sorted(Path(".").glob("神话人物表2_final.csv*")):
    try:
        with open(p, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if "faction" not in rows[0]:
            print(f"{p.name:<45} 无 faction 列 ({len(rows)} 行)")
            continue
        c = Counter(r["faction"] for r in rows)
        # 找 444/422/240 那个
        target = (c.get("民间",0), c.get("道",0), c.get("上古",0))
        mark = "  ★ 目标" if target == (444, 422, 240) else ""
        dist = " ".join(f"{k}:{v}" for k,v in sorted(c.items()))
        print(f"{p.name:<45} {len(rows)} 行  {dist}{mark}")
    except Exception as e:
        print(f"{p.name:<45} 读取失败: {e}")