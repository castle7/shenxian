#!/usr/bin/env python3
"""扫描名字不同、但可能是同神的可疑条目"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

PAREN = re.compile(r'[（(].*?[）)]')
PREFIX_RE = re.compile(r'^列仙全传卷[一二三四五六七八九]·(.+)$')


def norm(s):
    if not s:
        return ""
    s = PAREN.sub("", s.strip())
    return re.sub(r'\s+', '', s)


def strip_prefix(s):
    m = PREFIX_RE.match(s)
    return m.group(1) if m else s


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = find_csv()
        if path is None:
            print("❌ 找不到 神话人物表2_final.csv")
            print("请用：python scripts\\check_dupes.py <csv路径>")
            sys.exit(1)

    print(f"读取: {path.resolve()}")
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print(f"共 {len(rows)} 条\n")

    # 1. 名字归一后仍有重复（含前缀剥离）
    key_index = defaultdict(list)
    for r in rows:
        k = strip_prefix(norm(r["name"]))
        if k:
            key_index[k].append(r)

    print("=== 归一化后仍重复的名字 ===")
    n = 0
    for k, items in key_index.items():
        if len(items) > 1:
            n += 1
            print(f"  {k}: {[i['id'] + ' ' + i['name'] for i in items]}")
    if n == 0:
        print("  （无）")

    # 2. 别名交叉引用检测
    print("\n=== 别名交叉引用（可疑同神）===")
    name_to_row = {}
    for r in rows:
        name_to_row[norm(r["name"])] = r

    found = 0
    for r in rows:
        aliases = [norm(a) for a in (r.get("aliases") or "").split("|") if a.strip()]
        for a in aliases:
            if a and a in name_to_row and name_to_row[a]["id"] != r["id"]:
                other = name_to_row[a]
                print(f"  {r['id']} {r['name']} 的别名 '{a}' == {other['id']} {other['name']}")
                found += 1
    if found == 0:
        print("  （无）")

    # 3. notes 里提到其他条目名字
    print("\n=== notes 交叉引用（前 30 条）===")
    found = 0
    for r in rows:
        note = r.get("notes") or ""
        rn = norm(r["name"])
        for name, other in name_to_row.items():
            if len(name) < 2:
                continue
            if name in note and other["id"] != r["id"] and name != rn:
                print(f"  {r['id']} {r['name']} 的备注提到 '{name}' ({other['id']})")
                found += 1
                if found >= 30:
                    break
        if found >= 30:
            break
    if found == 0:
        print("  （无）")


if __name__ == "__main__":
    main()