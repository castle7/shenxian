#!/usr/bin/env python3
"""
神话人物表2 · 导出 GEXF（Gephi 可读）
输入：神话人物表2_final.csv
输出：data/deities.gexf

Gephi 打开后：
- 节点颜色 = 阵营
- 节点大小 = 度数
- 节点标签 = 名称
- 边颜色 = 关系类型
- 属性面板可见 faction / niche / sources / functions / time_tags
"""
import csv
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape


# ============================================================
# 阵营颜色（十六进制，无 #）
# ============================================================
FACTION_COLORS = {
    "佛":   "E0B84A",
    "道":   "4DB8B8",
    "冥":   "9B59B6",
    "民间": "58A6FF",
    "精怪": "3FB950",
    "上古": "E67E22",
}

# 关系类型颜色
REL_COLORS = {
    "师承":  "58A6FF",
    "部属":  "3FB950",
    "部将":  "3FB950",
    "配偶":  "F778BA",
    "敌对":  "F85149",
    "从属":  "79C0FF",
    "并祀":  "D29922",
    "并称":  "D29922",
    "同源":  "8B949E",
    "化身":  "BC8CFF",
    "同神":  "8B949E",
}


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def split_multi(s):
    if not s or s in ("—", "无载"):
        return []
    return [x.strip() for x in s.split("|") if x.strip()]


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("data") / "deities.gexf"
    out.parent.mkdir(parents=True, exist_ok=True)

    if path is None or not path.exists():
        print("❌ 找不到 神话人物表2_final.csv")
        sys.exit(1)

    print(f"输入: {path.resolve()}")
    print(f"输出: {out.resolve()}")

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    # ============================================================
    # 计算度数
    # ============================================================
    in_deg = Counter()
    out_deg = Counter()

    valid_ids = {r["id"] for r in rows}
    edges = []

    for r in rows:
        rel = r.get("relations_summary", "")
        if not rel or rel in ("—", "无载"):
            continue
        for item in rel.split("|"):
            item = item.strip()
            if not item or ":" not in item:
                continue
            rel_type, target = item.split(":", 1)
            rel_type = rel_type.replace("R-", "").strip()
            target = target.strip()
            if target not in valid_ids:
                continue
            edges.append({
                "source": r["id"],
                "target": target,
                "type": rel_type,
            })
            out_deg[r["id"]] += 1
            in_deg[target] += 1

    max_deg = max(
        max(in_deg.values() or [0]),
        max(out_deg.values() or [0]),
        1
    )

    # ============================================================
    # 生成 XML
    # ============================================================
    nodes_xml = []
    import math
    for r in rows:
        rid = r["id"]
        name = escape(r["name"] or "")
        faction = r.get("faction", "民间") or "民间"
        faction_all = r.get("faction_all", "") or ""
        niche = r.get("ecological_niche", "") or ""
        sources = r.get("sources", "") or ""
        functions = r.get("functions", "") or ""
        time_tags = r.get("time_tags", "") or ""

        color = FACTION_COLORS.get(faction, "58A6FF")
        deg = in_deg[rid] + out_deg[rid]
        # 对数压缩，防止入度极高的节点爆掉
        size = 6 + 24 * (math.log(deg + 1) / math.log(max_deg + 1))

        nodes_xml.append(f'''    <node id="{rid}" label="{name}">
      <attvalues>
        <attvalue for="faction" value="{escape(faction)}"/>
        <attvalue for="faction_all" value="{escape(faction_all)}"/>
        <attvalue for="niche" value="{escape(niche)}"/>
        <attvalue for="sources" value="{escape(sources)}"/>
        <attvalue for="functions" value="{escape(functions)}"/>
        <attvalue for="time_tags" value="{escape(time_tags)}"/>
        <attvalue for="degree" value="{deg}"/>
        <attvalue for="in_degree" value="{in_deg[rid]}"/>
        <attvalue for="out_degree" value="{out_deg[rid]}"/>
      </attvalues>
      <viz:color r="{int(color[0:2], 16)}" g="{int(color[2:4], 16)}" b="{int(color[4:6], 16)}"/>
      <viz:size value="{size:.2f}"/>
    </node>''')

    edges_xml = []
    for i, e in enumerate(edges):
        color = REL_COLORS.get(e["type"], "8B949E")
        edges_xml.append(
            f'''    <edge id="e{i}" source="{e["source"]}" target="{e["target"]}" label="{escape(e["type"])}">
      <attvalues>
        <attvalue for="rel_type" value="{escape(e["type"])}"/>
      </attvalues>
      <viz:color r="{int(color[0:2], 16)}" g="{int(color[2:4], 16)}" b="{int(color[4:6], 16)}"/>
    </edge>'''
        )

    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<gexf xmlns="http://www.gexf.net/1.3"
      xmlns:viz="http://www.gexf.net/1.3/viz"
      xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      xsi:schemaLocation="http://www.gexf.net/1.3 http://www.gexf.net/1.3/gexf.xsd"
      version="1.3">
  <meta lastmodifieddate="2026-10-08">
    <creator>myth-graph export_gexf.py</creator>
    <description>神话人物图谱 · 1986 神 / 1544 关系</description>
  </meta>
  <graph mode="static" defaultedgetype="directed">
    <attributes class="node">
      <attribute id="faction" title="阵营" type="string"/>
      <attribute id="faction_all" title="全部阵营" type="string"/>
      <attribute id="niche" title="生态位" type="string"/>
      <attribute id="sources" title="来源" type="string"/>
      <attribute id="functions" title="功能" type="string"/>
      <attribute id="time_tags" title="时间" type="string"/>
      <attribute id="degree" title="总度数" type="integer"/>
      <attribute id="in_degree" title="入度" type="integer"/>
      <attribute id="out_degree" title="出度" type="integer"/>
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

    print(f"\n✅ 完成")
    print(f"   节点: {len(nodes_xml)}")
    print(f"   边:   {len(edges_xml)}")
    print(f"   文件: {out.resolve()}")
    print(f"\nGephi 导入步骤:")
    print(f"   1. File → Open → 选择 deities.gexf")
    print(f"   2. Layout → ForceAtlas 2 → Run")
    print(f"   3. Appearance → Nodes → Color → faction")
    print(f"   4. Appearance → Nodes → Size → degree")
    print(f"   5. Appearance → Edges → Color → rel_type")


if __name__ == "__main__":
    main()