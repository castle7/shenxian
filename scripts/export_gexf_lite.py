#!/usr/bin/env python3
"""
神话人物表2 · 导出精简 GEXF
- 过滤掉批量关系：敌对、从属
- 只保留度数 >= 1 的节点
- 输出：data/deities_lite.gexf
"""
import csv
import sys
import math
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

FACTION_COLORS = {
    "佛": "E0B84A", "道": "4DB8B8", "冥": "9B59B6",
    "民间": "58A6FF", "精怪": "3FB950", "上古": "E67E22",
}
REL_COLORS = {
    "师承": "58A6FF", "部属": "3FB950", "部将": "3FB950",
    "配偶": "F778BA", "敌对": "F85149", "从属": "79C0FF",
    "并祀": "D29922", "并称": "D29922", "同源": "8B949E",
    "化身": "BC8CFF", "同神": "8B949E",
}

# 只保留这些关系类型
KEEP_TYPES = {"师承", "部属", "部将", "配偶",  "化身", "同源"}


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    out = Path("data/deities_lite.gexf")

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    valid_ids = {r["id"] for r in rows}

    # 收集边（只保留 KEEP_TYPES）
    edges = []
    used = set()
    for r in rows:
        rel = r.get("relations_summary", "")
        if not rel or rel in ("—", "无载"):
            continue
        for item in rel.split("|"):
            item = item.strip()
            if ":" not in item:
                continue
            rel_type, target = item.split(":", 1)
            rel_type = rel_type.replace("R-", "").strip()
            target = target.strip()
            if rel_type not in KEEP_TYPES:
                continue
            if target not in valid_ids:
                continue
            edges.append({"source": r["id"], "target": target, "type": rel_type})
            used.add(r["id"])
            used.add(target)

    print(f"过滤后：{len(used)} 个节点，{len(edges)} 条边")

    # 度数
    deg = Counter()
    for e in edges:
        deg[e["source"]] += 1
        deg[e["target"]] += 1

    max_deg = max(deg.values() or [1])
    rows_used = [r for r in rows if r["id"] in used]

    nodes_xml = []
    for r in rows_used:
        rid = r["id"]
        faction = r.get("faction", "民间") or "民间"
        color = FACTION_COLORS.get(faction, "58A6FF")
        d = deg[rid]
        size = 6 + 24 * (math.log(d + 1) / math.log(max_deg + 1))
        nodes_xml.append(f'''    <node id="{rid}" label="{escape(r["name"])}">
      <attvalues>
        <attvalue for="faction" value="{escape(faction)}"/>
        <attvalue for="niche" value="{escape(r.get("ecological_niche",""))}"/>
        <attvalue for="time_tags" value="{escape(r.get("time_tags",""))}"/>
        <attvalue for="degree" value="{d}"/>
      </attvalues>
      <viz:color r="{int(color[0:2],16)}" g="{int(color[2:4],16)}" b="{int(color[4:6],16)}"/>
      <viz:size value="{size:.2f}"/>
    </node>''')

    edges_xml = []
    for i, e in enumerate(edges):
        color = REL_COLORS.get(e["type"], "8B949E")
        edges_xml.append(
            f'''    <edge id="e{i}" source="{e["source"]}" target="{e["target"]}" label="{escape(e["type"])}">
      <attvalues><attvalue for="rel_type" value="{escape(e["type"])}"/></attvalues>
      <viz:color r="{int(color[0:2],16)}" g="{int(color[2:4],16)}" b="{int(color[4:6],16)}"/>
    </edge>'''
        )

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<gexf xmlns="http://www.gexf.net/1.3"
      xmlns:viz="http://www.gexf.net/1.3/viz"
      version="1.3">
  <graph mode="static" defaultedgetype="directed">
    <attributes class="node">
      <attribute id="faction" title="阵营" type="string"/>
      <attribute id="niche" title="生态位" type="string"/>
      <attribute id="time_tags" title="时间" type="string"/>
      <attribute id="degree" title="度数" type="integer"/>
    </attributes>
    <attributes class="edge">
      <attribute id="rel_type" title="关系类型" type="string"/>
    </attributes>
    <nodes count="{len(nodes_xml)}">
{chr(10).join(nodes_xml)}
    </nodes>
    <edges count="{len(edges_xml)}">
{chr(10).join(edges_xml)}
    </edges>
  </graph>
</gexf>
'''
    out.write_text(xml, encoding="utf-8")
    print(f"✅ 输出: {out.resolve()}")


if __name__ == "__main__":
    main()