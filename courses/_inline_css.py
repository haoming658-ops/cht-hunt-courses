# -*- coding: utf-8 -*-
"""
將 courses/styles.css 內嵌到所有 HTML，解決雲端／手機「點開單檔無樣式」。
之後若改了 styles.css，請再執行一次本腳本：
  python courses/_inline_css.py
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")
# 避免 </style> 被提早關閉
CSS_SAFE = CSS.replace("</style>", "<\\/style>")

STYLE_BLOCK = (
    "  <!-- cht-inline-css: 雲端／手機單檔可讀；來源 styles.css -->\n"
    f'  <style id="cht-inline-css">\n{CSS_SAFE}\n  </style>'
)

LINK_RE = re.compile(
    r'[ \t]*<link\s+rel="stylesheet"\s+href="(?:\.\./)?styles\.css"\s*/?>\s*\n?',
    re.I,
)
INLINE_RE = re.compile(
    r'[ \t]*<!-- cht-inline-css:.*?-->\s*\n'
    r'[ \t]*<style id="cht-inline-css">.*?</style>\s*\n?',
    re.I | re.S,
)

updated = 0
skipped = 0
for path in sorted(ROOT.rglob("*.html")):
    text = path.read_text(encoding="utf-8")
    # 先清掉舊內嵌，再清掉 link，再插入
    text2 = INLINE_RE.sub("", text)
    if LINK_RE.search(text2):
        text2 = LINK_RE.sub(STYLE_BLOCK + "\n", text2, count=1)
    elif 'id="cht-inline-css"' not in text2:
        # 沒有 link 也沒有 inline：插在 </title> 後或 </head> 前
        if "</title>" in text2:
            text2 = text2.replace("</title>", "</title>\n" + STYLE_BLOCK, 1)
        elif "</head>" in text2:
            text2 = text2.replace("</head>", STYLE_BLOCK + "\n</head>", 1)
        else:
            print("skip (no head):", path.relative_to(ROOT))
            skipped += 1
            continue
    else:
        # 已有殘留 inline？重寫
        text2 = INLINE_RE.sub(STYLE_BLOCK + "\n", text2, count=1)

    if text2 != text:
        path.write_text(text2, encoding="utf-8")
        updated += 1

print(f"inlined CSS into {updated} HTML files (skipped={skipped})")
print(f"css bytes={len(CSS_SAFE)}")
