# -*- coding: utf-8 -*-
"""Fix over-conversion artifacts for Taiwan infosec wording."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent

FIXES = [
    # OpenCC / EXTRA over-corrections
    ("例項", "實例"),
    ("許可權", "權限"),
    ("賬單", "帳單"),
    ("賬號", "帳號"),
    ("賬戶", "帳戶"),
    ("通報物件", "通報對象"),
    ("保護物件", "保護標的"),
    ("攻擊物件", "攻擊目標"),
    ("目標物件", "目標對象"),
    ("物件儲存", "物件儲存"),  # keep
    ("學習物件", "學習目標"),
    ("分析物件", "分析對象"),
    ("調查物件", "調查對象"),
    ("監控物件", "監控對象"),
    ("面向物件", "物件導向"),
    ("物件導向", "物件導向"),
    ("對物件", "對對象"),
    ("給物件", "給對象"),
    ("與物件", "與對象"),
    ("的物件", "的對象"),
    ("等物件", "等對象"),
    ("多個物件", "多個對象"),
    ("各個物件", "各個對象"),
    ("相關物件", "相關對象"),
    ("利害關係物件", "利害關係人"),
    # prefer 權限 over 許可權 already done
    ("金鑰詞", "關鍵詞"),
    ("關鍵字", "關鍵詞"),
    ("資訊保安", "資訊安全"),
    ("網絡", "網路"),
    ("數位取證", "數位鑑識"),
    ("取證", "鑑識"),
    ("程式碼碼", "程式碼"),
    ("使用者者", "使用者"),
    ("登入入", "登入"),
    ("軟體體", "軟體"),
    ("資料料", "資料"),
    ("檔案案", "檔案"),
    ("伺服器器", "伺服器"),
    ("閘道道", "閘道"),
    ("組態態", "組態"),
    ("營運運", "營運"),
    ("維運運", "維運"),
    ("獵捕捕", "獵捕"),
    ("常駐駐", "常駐"),
    ("區塊塊", "區塊"),
    ("質量量", "品質"),
    # UI labels
    ("ex-label\">實例", "ex-label\">實例"),
    ("記憶口訣", "記憶口訣"),
    ("為何重要", "為何重要"),
    # common TW infosec
    ("漏洞利用", "弱點利用"),
    ("安全漏洞", "資安弱點"),
    ("漏洞", "弱點"),  # may be too aggressive for CVE context - CVE often still 漏洞 in TW
]

# Soften: don't blanket 漏洞→弱點; remove that
FIXES = [(a, b) for a, b in FIXES if a != "漏洞"]


def main() -> None:
    n = 0
    keep_object = ("物件導向", "物件儲存", "物件檔", "JSON 物件", "STIX 物件", "物件模型", "STIX物件")
    for path in list(ROOT.rglob("*.html")) + [ROOT / "styles.css"]:
        if not path.exists() or path.name.startswith("_"):
            continue
        raw = path.read_text(encoding="utf-8")
        new = raw
        for a, b in FIXES:
            new = new.replace(a, b)
        ph: dict[str, str] = {}
        for k in keep_object:
            if k in new:
                key = f"__KEEP_OBJ_{len(ph)}__"
                ph[key] = k
                new = new.replace(k, key)
        new = new.replace("物件", "對象")
        for key, val in ph.items():
            new = new.replace(key, val)
        if new != raw:
            path.write_text(new, encoding="utf-8", newline="\n")
            n += 1
            print("FIX", path.relative_to(ROOT))
    print("DONE", n)


if __name__ == "__main__":
    main()
