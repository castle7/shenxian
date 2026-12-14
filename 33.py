import chardet

with open("神话人物表2.csv", "rb") as f:
    raw = f.read()

enc = chardet.detect(raw[:200000])["encoding"] or "utf-8"
if enc.lower() in ("gb2312", "gb18030"):
    enc = "gbk"
text = raw.decode(enc, errors="replace")

# 打印前3行原始内容
for i, line in enumerate(text.splitlines()[:3]):
    print(f"第{i+1}行 repr:")
    print(repr(line[:200]))
    print()