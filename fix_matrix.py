from pathlib import Path

p = Path("web/matrix.html")
html = p.read_text(encoding="utf-8")

if "d3@7" in html or "d3.min.js" in html:
    print("d3 已存在，无需插入")
else:
    old = '<meta charset="UTF-8">'
    new = ('<meta charset="UTF-8">\n'
           '<script src="https://cdn.bootcdn.net/ajax/libs/d3/7.9.0/d3.min.js"></script>')
    html = html.replace(old, new, 1)
    p.write_text(html, encoding="utf-8")
    print("已插入 d3 引入")