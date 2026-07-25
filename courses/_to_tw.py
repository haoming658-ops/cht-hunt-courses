# -*- coding: utf-8 -*-
"""Convert course materials to Traditional Chinese with Taiwan phrasing."""
from __future__ import annotations

import re
from pathlib import Path

from opencc import OpenCC

ROOT = Path(__file__).resolve().parent
cc = OpenCC("s2twp")

# Ordered longer-first where needed
EXTRA: list[tuple[str, str]] = [
    ("威脅狩獵", "威脅獵捕"),
    ("數字取證", "數位鑑識"),
    ("數位取證", "數位鑑識"),
    ("數字鑑識", "數位鑑識"),
    ("信息安全", "資訊安全"),
    ("网络安全", "網路安全"),
    ("雲計算", "雲端運算"),
    ("機器學習", "機器學習"),
    ("深度學習", "深度學習"),
    ("人工智能", "人工智慧"),
    ("活動目錄", "Active Directory"),
    ("組策略", "群組原則"),
    ("組原則", "群組原則"),
    ("域控制器", "網域控制站"),
    ("單點登錄", "單一簽入"),
    ("單點登入", "單一簽入"),
    ("訪問控制", "存取控制"),
    ("訪問令牌", "存取權杖"),
    ("命令行", "命令列"),
    ("進程樹", "程序樹"),
    ("父進程", "父程序"),
    ("子進程", "子程序"),
    ("計劃任務", "排程工作"),
    ("計畫任務", "排程工作"),
    ("註冊表", "登錄檔"),
    ("郵件網關", "郵件閘道"),
    ("回歸測試", "迴歸測試"),
    ("測試用例", "測試案例"),
    ("項目經理", "專案經理"),
    ("源代碼", "原始碼"),
    ("驅動程序", "驅動程式"),
    ("應用程序", "應用程式"),
    ("安裝程序", "安裝程式"),
    ("字符串", "字串"),
    ("異常處理", "例外處理"),
    ("剪貼板", "剪貼簿"),
    ("剪切板", "剪貼簿"),
    ("對象存儲", "物件儲存"),
    ("虛擬機", "虛擬機器"),
    ("容器鏡像", "容器映像檔"),
    ("時間戳", "時間戳記"),
    ("元數據", "中繼資料"),
    ("元資料", "中繼資料"),
    ("局域網", "區域網路"),
    ("互聯網", "網際網路"),
    ("負載均衡", "負載平衡"),
    ("身份驗證", "身分驗證"),
    ("身份認證", "身分認證"),
    ("多因素", "多重要素"),
    ("雙因素", "雙重認證"),
    ("遠程桌面", "遠端桌面"),
    ("終端安全", "端點資安"),
    ("終端檢測", "端點偵測"),
    ("運營化", "營運化"),
    ("可運營", "可營運"),
    ("狩猎", "獵捕"),
    ("狩獵", "獵捕"),
    ("取证", "鑑識"),
    ("取證", "鑑識"),
    ("运维", "維運"),
    ("運維", "維運"),
    ("复盘", "事後檢討"),
    ("復盤", "事後檢討"),
    ("闭环", "閉環"),
    ("登錄", "登入"),
    ("登录", "登入"),
    ("默認", "預設"),
    ("默认", "預設"),
    ("黑客", "駭客"),
    ("殺毒", "防毒"),
    ("补丁", "修補程式"),
    ("補丁", "修補程式"),
    ("封禁", "封鎖"),
    ("失陷", "淪陷"),
    ("持久化", "常駐"),
    ("提權", "權限提升"),
    ("遠程", "遠端"),
    ("會話", "工作階段"),
    ("訪問", "存取"),
    ("網關", "閘道"),
    ("內核", "核心"),
    ("調試", "除錯"),
    ("調用", "呼叫"),
    ("變量", "變數"),
    ("數組", "陣列"),
    ("指針", "指標"),
    ("布爾", "布林"),
    ("創建", "建立"),
    ("接口", "介面"),
    ("端口", "埠"),
    ("帶寬", "頻寬"),
    ("緩存", "快取"),
    ("哈希", "雜湊"),
    ("字節", "位元組"),
    ("屏幕", "螢幕"),
    ("鼠標", "滑鼠"),
    ("打印", "列印"),
    ("硬盤", "硬碟"),
    ("磁盤", "磁碟"),
    ("內存", "記憶體"),
    ("視頻", "影片"),
    ("短信", "簡訊"),
    ("質量", "品質"),
    ("場景", "情境"),
    ("反饋", "回饋"),
    ("優先級", "優先順序"),
    ("組件", "元件"),
    ("插件", "外掛"),
    ("擴展", "擴充"),
    ("兼容", "相容"),
    ("性能", "效能"),
    ("搜索", "搜尋"),
    ("鏈接", "連結"),
    ("連接", "連線"),
    ("支持", "支援"),
    ("獲取", "取得"),
    ("代碼", "程式碼"),
    ("算法", "演算法"),
    ("異步", "非同步"),
    ("線程", "執行緒"),
    ("模塊", "模組"),
    ("對象", "物件"),
    ("芯片", "晶片"),
    ("軟件", "軟體"),
    ("硬件", "硬體"),
    ("固件", "韌體"),
    ("服務器", "伺服器"),
    ("數據庫", "資料庫"),
    ("數據中心", "資料中心"),
    ("數據包", "封包"),
    ("數據", "資料"),
    ("網絡", "網路"),
    ("文件夾", "資料夾"),
    ("賬號", "帳號"),
    ("賬戶", "帳戶"),
    ("身份", "身分"),
    ("郵箱", "電子郵件信箱"),
    ("全棧", "全端"),
    ("項目", "專案"),
    ("社区", "社群"),
    ("社區", "社群"),
    ("用户", "使用者"),
    ("用戶端", "用戶端"),
    ("用戶", "使用者"),
    ("运营", "營運"),
    ("運營", "營運"),
    ("抓包", "封包擷取"),
    ("反彙編", "反組譯"),
    ("弱口令", "弱密碼"),
    ("快捷方式", "捷徑"),
    ("快捷鍵", "快速鍵"),
    ("鏡像檔", "映像檔"),
    ("共享資料夾", "共用資料夾"),
]


def convert_text(s: str) -> str:
    s = cc.convert(s)
    for a, b in EXTRA:
        s = s.replace(a, b)
    return s


def convert_html(content: str) -> str:
    content = content.replace('lang="zh-Hans"', 'lang="zh-Hant"')
    content = content.replace("lang='zh-Hans'", "lang='zh-Hant'")

    attr_pat = re.compile(
        r'\b(href|src|class|id|data-enriched|style|content|http-equiv|charset|name|type|rel|aria-[\w-]+)\s*=\s*("[^"]*"|\'[^\']*\')',
        re.I,
    )
    placeholders: dict[str, str] = {}

    def stash_attr(m: re.Match) -> str:
        key = f"__ATTR_{len(placeholders)}__"
        placeholders[key] = m.group(0)
        return key

    protected = attr_pat.sub(stash_attr, content)
    tags: dict[str, str] = {}

    def stash_tag(m: re.Match) -> str:
        key = f"__TAG_{len(tags)}__"
        tags[key] = m.group(0)
        return key

    protected = re.sub(r"</?[a-zA-Z][^>]*>", stash_tag, protected)
    protected = convert_text(protected)
    for k, v in tags.items():
        protected = protected.replace(k, v)
    for k, v in placeholders.items():
        protected = protected.replace(k, v)
    return protected


def main() -> None:
    files = [
        p
        for p in ROOT.rglob("*")
        if p.is_file()
        and p.suffix.lower() in {".html", ".css", ".md", ".txt"}
        and not p.name.startswith(("_gen", "_enrich", "_to_tw", "_convert"))
    ]
    n = 0
    for path in sorted(files):
        raw = path.read_text(encoding="utf-8")
        new = convert_html(raw) if path.suffix.lower() == ".html" else convert_text(raw)
        if new != raw:
            path.write_text(new, encoding="utf-8", newline="\n")
            n += 1
            print("OK", path.relative_to(ROOT))
    print(f"DONE converted_files={n} scanned={len(files)}")


if __name__ == "__main__":
    main()
