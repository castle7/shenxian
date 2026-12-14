#!/usr/bin/env python3
"""
神话人物表2 · merge_v13
处理 v12 残留的最后 7 组真重复（节日名/神团名同义）
输入：神话人物表2_final.csv（v12 输出）
输出：神话人物表2_final_v13.csv + merge_v13_report.csv
"""
import csv
import re
import io
import chardet
from collections import OrderedDict

ID_PATTERN = re.compile(r'^S\d+$')


# 真重复组（根 ID ← 要并入的 ID）
MERGE_GROUPS = [
    ("S1607", ["S1964"]),   # 春节请神 ← 元旦请神
    ("S1608", ["S1958"]),   # 元宵请神 ← 上元请神
    ("S1862", ["S1844"]),   # 五方五帝 ← 五方帝
    ("S1863", ["S1742"]),   # 六司星君 ← 六司
    ("S1864", ["S1743"]),   # 七元星君 ← 七元
    ("S1865", ["S1744"]),   # 八极神 ← 八极
    ("S1866", ["S1745"]),   # 九曜星君 ← 九曜
    # ("S011", ["S297"]),   # 二郎神 ← 赵昱（可选，默认注释掉）
]


# ============================================================
# 读取
# ============================================================
def read_any(path):
    with open(path, "rb") as f:
        raw = f.read()
    enc = chardet.detect(raw[:200000])["encoding"] or "utf-8"
    if enc.lower() in ("gb2312", "gb18030"):
        enc = "gbk"
    print(f"检测到编码: {enc}")
    text = raw.decode(enc, errors="replace")
    lines = text.splitlines()
    lines = [l for l in lines if not re.match(r'^\s*\|?[\s\-:|]+\|?\s*$', l)]
    cleaned = []
    for line in lines:
        line = line.strip()
        if line.startswith('"') and line.endswith('"'):
            line = line[1:-1]
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|"):
            line = line[:-1]
        cleaned.append(line)
    reader = csv.reader(io.StringIO("\n".join(cleaned)))
    all_rows = list(reader)
    fields = [f.strip() for f in all_rows[0]]
    print(f"实际列名: {fields}")
    rows = []
    for row in all_rows[1:]:
        if len(row) == len(fields):
            rows.append(dict(zip(fields, row)))
        else:
            padded = row + [""] * (len(fields) - len(row))
            rows.append(dict(zip(fields, padded[:len(fields)])))
    return rows, fields


def clean_multi(value):
    if not value or value in ("—", "无载", " "):
        return value or "—"
    parts = value.split("|")
    seen, result = set(), []
    for p in parts:
        p = p.strip()
        if not p or ID_PATTERN.match(p):
            continue
        if p not in seen:
            seen.add(p)
            result.append(p)
    return "|".join(result) if result else "—"


def fix_relations(value, self_id, rev_map):
    if not value or value in ("—", "无载"):
        return value or "—"
    parts, seen = [], set()
    for item in value.split("|"):
        item = item.strip()
        if not item or ":" not in item:
            continue
        rel_type, target = item.split(":", 1)
        target = rev_map.get(target.strip(), target.strip())
        if target == self_id:
            continue
        key = f"{rel_type}:{target}"
        if key in seen:
            continue
        seen.add(key)
        parts.append(key)
    return "|".join(parts) if parts else "—"


# ============================================================
# 并查集
# ============================================================
parent = {}

def find(x):
    if x not in parent:
        parent[x] = x
        return x
    if parent[x] != x:
        parent[x] = find(parent[x])
    return parent[x]

def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        if int(re.sub(r'\D', '', ra) or 0) <= int(re.sub(r'\D', '', rb) or 0):
            parent[rb] = ra
        else:
            parent[ra] = rb


def score(row):
    return sum(1 for v in row.values() if v and v not in ("", "无载", "—", " "))


def merge_group(items):
    items.sort(key=score, reverse=True)
    base = items[0].copy()

    aliases = set()
    for it in items:
        a = it.get("aliases", "") or ""
        if a and a not in ("—", "无载"):
            aliases.update(p for p in a.split("|")
                           if p.strip() and not ID_PATTERN.match(p))
        n = it.get("name", "").strip()
        if n and n != base["name"]:
            aliases.add(n)
    aliases.discard(base["name"])
    base["aliases"] = "|".join(sorted(aliases)) if aliases else "—"

    multi_fields = ["ecological_niche", "sources", "functions", "time_tags",
                    "texts", "spaces", "worship_modes", "documentary_basis", "rituals"]
    for field in multi_fields:
        vals = set()
        for it in items:
            v = it.get(field, "")
            if v and v not in ("—", "无载"):
                vals.update(p for p in v.split("|") if p)
        base[field] = "|".join(sorted(vals)) if vals else "—"

    rels = set()
    for it in items:
        r = it.get("relations_summary", "")
        if r and r not in ("—", "无载"):
            rels.update(p for p in r.split("|") if p and ":" in p)
    base["relations_summary"] = "|".join(sorted(rels)) if rels else "—"

    notes = set()
    for it in items:
        n = it.get("notes", "")
        if n and n not in ("—", "无载"):
            notes.add(n)
    base["notes"] = "|".join(sorted(notes)) if notes else "—"

    return base


# ============================================================
# 主流程
# ============================================================
def main():
    rows, fields = read_any("神话人物表2_final.csv")
    print(f"输入行数: {len(rows)}")

    multi_fields = ["aliases", "ecological_niche", "sources", "functions", "time_tags",
                    "texts", "spaces", "worship_modes", "documentary_basis", "rituals"]
    for r in rows:
        for f in multi_fields:
            r[f] = clean_multi(r.get(f, ""))

    # 合并
    pairs = 0
    for root_id, sub_ids in MERGE_GROUPS:
        for sub_id in sub_ids:
            union(root_id, sub_id)
            pairs += 1
    print(f"合并组: {len(MERGE_GROUPS)}，共 {pairs} 对")

    # 分组
    groups = OrderedDict()
    for r in rows:
        root = find(r["id"])
        groups.setdefault(root, []).append(r)

    rev_map = {}
    for root, items in groups.items():
        for it in items:
            rev_map[it["id"]] = root

    merged, report = [], []
    for root, items in groups.items():
        base = merge_group(items)
        base["id"] = root
        merged.append(base)
        if len(items) > 1:
            report.append({
                "merged_id": root,
                "merged_name": base["name"],
                "source_ids": "|".join(sorted(x["id"] for x in items)),
                "source_names": "|".join(sorted(set(x["name"] for x in items))),
                "count": len(items),
            })

    for r in merged:
        r["relations_summary"] = fix_relations(
            r.get("relations_summary", ""),
            r["id"],
            rev_map
        )

    merged.sort(key=lambda r: (int(re.sub(r'\D', '', r["id"]) or 0), r["id"]))

    with open("神话人物表2_final_v13.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(merged)

    with open("merge_v13_report.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["merged_id", "merged_name",
                                          "source_ids", "source_names", "count"])
        w.writeheader()
        w.writerows(report)

    print(f"输出行数: {len(merged)}")
    print(f"合并了: {len(rows) - len(merged)} 个条目")
    print(f"输出: 神话人物表2_final_v13.csv")
    print(f"报告: merge_v13_report.csv")


if __name__ == "__main__":
    main()