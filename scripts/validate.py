#!/usr/bin/env python3
"""数据校验：ID 唯一性、关系完整性、字段合法性"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

ID_PATTERN = re.compile(r'^S\d+$')
REL_PATTERN = re.compile(r'^R-[^:]+:S\d+$')

EXTERNAL_REFS = {
    "S394", "S671", "S766", "S292",
    "S291", "S422", "S101", "S338", "S410", "S408",
    "S413", "S414", "S415", "S416", "S417", "S1000",
    "S1491",
}


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def validate(rows):
    errors, warnings = [], []

    ids = [r["id"] for r in rows]
    for k, v in Counter(ids).items():
        if v > 1:
            errors.append(f"重复 ID: {k} (出现 {v} 次)")

    idset = set(ids)

    for r in rows:
        if not ID_PATTERN.match(r["id"]):
            errors.append(f"ID 格式错误: {r['id']}")

    for r in rows:
        rel = r.get("relations_summary", "")
        if not rel or rel in ("—", "无载"):
            continue
        for item in rel.split("|"):
            item = item.strip()
            if not item:
                continue
            if not REL_PATTERN.match(item):
                errors.append(f"{r['id']} 关系格式错误: {item}")
                continue
            target = item.split(":")[1]
            if target not in idset and target not in EXTERNAL_REFS:
                warnings.append(f"{r['id']} {r['name']} 悬空关系: {item}")

    for r in rows:
        if not r.get("name"):
            errors.append(f"{r['id']} 缺少 name")

    for r in rows:
        for n in (r.get("ecological_niche") or "").split("|"):
            n = n.strip()
            if n and n not in ("—", "无载") and not re.match(r'^L\d+$', n):
                warnings.append(f"{r['id']} 生态位格式可疑: {n}")

    return errors, warnings


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = find_csv()
        if path is None:
            print("❌ 找不到 神话人物表2_final.csv")
            sys.exit(1)

    print(f"加载: {path.resolve()}")
    rows = load(path)
    print(f"共 {len(rows)} 条")

    errors, warnings = validate(rows)

    if errors:
        print(f"\n❌ 错误 {len(errors)} 条:")
        for e in errors[:80]:
            print("  " + e)
    else:
        print("\n✅ 无错误")

    if warnings:
        print(f"\n⚠ 警告 {len(warnings)} 条:")
        for w in warnings[:80]:
            print("  " + w)
    else:
        print("✅ 无警告")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()