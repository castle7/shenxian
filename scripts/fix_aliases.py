#!/usr/bin/env python3
"""
清理 aliases 字段里错误塞入的子条目名
输入：神话人物表2_final.csv
输出：神话人物表2_final.csv（原地覆盖，先备份）
"""
import csv
import shutil
import sys
from pathlib import Path

# 明确的别名黑名单：总目条 ID → 要剔除的别名
STRIP_ALIASES_FOR = {
    "S004": ["不空成就佛", "宝生佛", "欢喜佛", "毗卢遮那佛", "阿閦佛"],
    "S023": ["卞城王", "泰山王", "都市王", "平等王", "转轮王",
             "阎摩罗王", "阎罗王", "四大阎王"],
    "S040": ["不空羂索观音", "准胝观音", "十一面观音", "千手千眼观音",
             "圣观音", "如意轮观音", "数珠手观音", "杨枝观音", "水月观音",
             "白衣观音", "观音菩萨", "送子观音", "马头观音", "马郎妇观音"],
    "S047": ["千里眼", "顺风耳", "妈祖部将"],
    "S048": ["华佗", "孙思邈", "扁鹊", "妙应真人"],
    "S067": ["吴猛", "施岑", "甘戟", "肝烈", "许穆", "许翙", "许迈"],
    "S347": ["丘处机", "马钰", "谭处端", "刘处玄", "王处一",
             "郝大通", "孙不二"],
    "S041": ["五路财神", "利市仙官", "招财童子", "武财神",
             "进宝童子", "赵公明", "财神部属"],
    "S373": ["利市仙官", "招财童子", "进宝童子"],
    "S372": ["千里眼", "顺风耳"],
    "S1811": ["千里眼"],
    "S1812": ["顺风耳"],
    "S1311": ["文殊菩萨", "普贤菩萨"],
    "S1355": ["五百罗汉", "罗汉"],
    "S1592": ["五通神"],
    "S1312": ["虚空藏"],
    "S1641": ["除盖障"],
    "S1642": ["大势至"],
}


def find_csv(name="神话人物表2_final.csv"):
    here = Path(__file__).resolve().parent
    for p in [here / name, here.parent / name, Path.cwd() / name]:
        if p.exists():
            return p
    return None


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_csv()
    if path is None or not path.exists():
        print("❌ 找不到 神话人物表2_final.csv")
        sys.exit(1)

    # 备份
    bak = path.with_suffix(".csv.bak_aliases")
    shutil.copy(path, bak)
    print(f"备份: {bak}")
    print(f"处理: {path}")

    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys())

    fixed = 0
    for r in rows:
        if r["id"] not in STRIP_ALIASES_FOR:
            continue
        kill = set(STRIP_ALIASES_FOR[r["id"]])
        aliases = [a.strip() for a in (r.get("aliases") or "").split("|")
                   if a.strip() and a.strip() != "—"]
        before = len(aliases)
        aliases = [a for a in aliases if a not in kill]
        after = len(aliases)
        if before != after:
            fixed += 1
            r["aliases"] = "|".join(aliases) if aliases else "—"

    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(merged if False else rows)

    print(f"清理了 {fixed} 条记录")


if __name__ == "__main__":
    main()