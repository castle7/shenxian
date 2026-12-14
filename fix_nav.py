from pathlib import Path

# 每个文件要替换的 (旧片段, 新片段)
FIXES = {
    "web/index.html": [
        (
            '''    <div class="nav-links">
      <a href="/stats.html">统计</a>
      <a href="/sankey.html">Sankey</a>
      <a href="/relations.html">关系</a>
    </div>''',
            '''    <div class="nav-links">
      <a href="/stats.html">统计</a>
      <a href="/sankey.html">Sankey</a>
      <a href="/relations.html">关系权重</a>
      <a href="/matrix.html">关系矩阵</a>
    </div>'''
        ),
    ],
    "web/stats.html": [
        (
            '''  <a href="/">← 返回图谱</a>
  <a href="/sankey.html">→ Sankey 流量图</a>''',
            '''  <a href="/">← 返回图谱</a>
  <a href="/sankey.html">→ Sankey</a>
  <a href="/relations.html">→ 关系权重</a>
  <a href="/matrix.html">→ 关系矩阵</a>'''
        ),
    ],
    "web/sankey.html": [
        (
            '''  <a href="/">← 返回图谱</a>
  <a href="/stats.html">→ 数据统计</a>''',
            '''  <a href="/">← 返回图谱</a>
  <a href="/stats.html">→ 数据统计</a>
  <a href="/relations.html">→ 关系权重</a>
  <a href="/matrix.html">→ 关系矩阵</a>'''
        ),
    ],
}

for path_str, replacements in FIXES.items():
    p = Path(path_str)
    if not p.exists():
        print(f"⚠ 不存在: {path_str}")
        continue
    text = p.read_text(encoding="utf-8")
    changed = False
    for old, new in replacements:
        if old in text:
            text = text.replace(old, new, 1)
            changed = True
        elif new in text or "matrix.html" in text:
            print(f"  {path_str} 已包含 matrix 链接，跳过")
            changed = False
            break
    if changed:
        p.write_text(text, encoding="utf-8")
        print(f"✅ 更新: {path_str}")

print("\n完成。刷新浏览器查看。")