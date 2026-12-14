#!/usr/bin/env python3
"""CSV → JSON：deities_full.json / relations_full.json / search_index.json"""
import csv
import json
import os
import sys
from pathlib import Path


def split_multi(s):
    if not s or s in ("—", "无载"):
        return []
    return [x.strip() for x in s.split("|") if x.strip()]


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def find_csv(name="神话人物表2_final.csv"):
    """在脚本目录、上级目录、当前目录里找 CSV"""
    here = Path(__file__).resolve().parent
    candidates = [
        here / name,             # scripts/神话人物表2_final.csv
        here.parent / name,      # 项目根/神话人物表2_final.csv
        Path.cwd() / name,       # 当前工作目录
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def export(rows, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    deities = []
    relations = []
    search_index = {}

    for r in rows:
        d = {
            "id": r["id"],
            "name": r["name"],
            "aliases": split_multi(r.get("aliases")),
            "faction": r.get("faction", "民间"),
            "faction_all": split_multi(r.get("faction_all")),
            "ecological_niche": split_multi(r.get("ecological_niche")),
            "sources": split_multi(r.get("sources")),
            "functions": split_multi(r.get("functions")),
            "time_tags": split_multi(r.get("time_tags")),
            "texts": split_multi(r.get("texts")),
            "spaces": split_multi(r.get("spaces")),
            "worship_modes": split_multi(r.get("worship_modes")),
            "documentary_basis": split_multi(r.get("documentary_basis")),
            "rituals": split_multi(r.get("rituals")),
            "relations": [],
            "notes": r.get("notes", ""),
        }

        rel = r.get("relations_summary", "")
        if rel and rel not in ("—", "无载"):
            for item in rel.split("|"):
                item = item.strip()
                if not item or ":" not in item:
                    continue
                rel_type, target = item.split(":", 1)
                rel_type = rel_type.replace("R-", "")
                relations.append({
                    "source": r["id"],
                    "type": rel_type,
                    "target": target,
                })
                d["relations"].append({"type": rel_type, "target": target})

        deities.append(d)

        for name in [r["name"]] + d["aliases"]:
            if name and name not in search_index:
                search_index[name] = r["id"]

    with open(outdir / "deities_full.json", "w", encoding="utf-8") as f:
        json.dump(deities, f, ensure_ascii=False, indent=2)

    with open(outdir / "relations_full.json", "w", encoding="utf-8") as f:
        json.dump(relations, f, ensure_ascii=False, indent=2)

    with open(outdir / "search_index.json", "w", encoding="utf-8") as f:
        json.dump(search_index, f, ensure_ascii=False, indent=2)

    print(f"deities_full.json:   {len(deities)} 条")
    print(f"relations_full.json: {len(relations)} 条")
    print(f"search_index.json:   {len(search_index)} 条")
    print(f"输出目录: {outdir.resolve()}")


def main():
    # 命令行参数优先
    if len(sys.argv) > 1:
        src = Path(sys.argv[1])
    else:
        src = find_csv()
        if src is None:
            print("❌ 找不到 神话人物表2_final.csv")
            print("请在以下位置之一放置该文件：")
            print("  - scripts/神话人物表2_final.csv")
            print("  - 项目根/神话人物表2_final.csv")
            print("  - 当前目录/神话人物表2_final.csv")
            print("或命令行指定：")
            print("  python scripts/export.py <csv路径> [输出目录]")
            sys.exit(1)

    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent / "data"

    print(f"输入: {src.resolve()}")
    print(f"输出: {out.resolve()}")

    rows = load(src)
    export(rows, out)


if __name__ == "__main__":
    main()