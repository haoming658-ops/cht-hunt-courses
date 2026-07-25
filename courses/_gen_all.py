# -*- coding: utf-8 -*-
"""Generate detailed day pages for CHT courses #03-#20 at #01/#02 detail level."""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent

LEVEL = {
    "foundational": ("基礎", "foundational"),
    "intermediate": ("中階", "intermediate"),
    "advanced": ("高階", "advanced"),
}

def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def day_nav_html(n: int, cur: int) -> str:
    parts = []
    for i in range(1, n + 1):
        cls = ' class="current"' if i == cur else ""
        parts.append(f'<a{cls} href="day-{i:02d}.html">D{i}</a>')
    return "\n        ".join(parts)

def render(course, day, idx):
    n = len(course["days"])
    code, hub, folder = course["code"], course["hub"], course["folder"]
    lvl = course["level"]
    badge = LEVEL[lvl][1]
    prev = f'<a href="day-{idx-1:02d}.html">← Day {idx-1}</a>' if idx > 1 else f'<a href="../{hub}">#{code} 課程首頁</a>'
    if idx < n:
        nxt = f'<a href="day-{idx+1:02d}.html">Day {idx+1} →</a>'
    elif course.get("next_hub"):
        nxt = f'<a href="../{course["next_hub"]}">{esc(course["next_label"])} →</a>'
    else:
        nxt = f'<a href="../index.html">回總覽</a>'

    goals = "\n".join(f"          <li>{esc(g)}</li>" for g in day["goals"])
    sched = "\n".join(f'        <tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in day["schedule"])
    concepts = []
    for i, c in enumerate(day["concepts"], 1):
        body = "".join(f"<p>{esc(p)}</p>" for p in c.get("p", []))
        if c.get("b"):
            body += "<ul>\n" + "\n".join(f"<li>{esc(x)}</li>" for x in c["b"]) + "\n</ul>"
        why = f'<p class="why"><strong>為何重要：</strong>{esc(c["w"])}</p>' if c.get("w") else ""
        concepts.append(f'<div class="concept">\n        <h3>{i}. {esc(c["t"])}</h3>\n        {body}\n        {why}\n      </div>')
    acts = "\n".join(f"          <li>{esc(a)}</li>" for a in day["acts"])
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in day["tags"])
    checks = "\n".join(f"          <li>{esc(x)}</li>" for x in day["check"])
    close = ""
    if day.get("close"):
        close = f'<section><h2>銜接提示</h2><div class="note">{esc(day["close"])}</div></section>'

    return f'''<!DOCTYPE html>
<html lang="zh-Hans">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Day {idx} · {esc(day["title"])} · #{code}</title>
  <link rel="stylesheet" href="../styles.css" />
</head>
<body>
  <div class="wrap">
    <nav class="topnav">
      <a class="brand" href="../index.html">CHT <span>Hunt / Track</span></a>
      <div class="nav-links">
        {prev}
        <a href="../{hub}">#{code}</a>
        {nxt}
      </div>
    </nav>
    <header class="hero">
      <div class="eyebrow"><span class="badge {badge}">#{code} {esc(course["short"])}</span></div>
      <h1>Day {idx} · {esc(day["title"])}</h1>
      <p class="subtitle">{esc(day["sub"])}</p>
      <div class="day-nav">{day_nav_html(n, idx)}</div>
    </header>
    <section><h2>本日目標</h2><div class="panel"><ul>{goals}</ul></div></section>
    <section><h2>建議時段安排</h2><table class="schedule-table">{sched}</table></section>
    <section><h2>內容細節</h2>{" ".join(concepts)}</section>
    <section><h2>課堂活動</h2><div class="panel"><ol>{acts}</ol></div></section>
    <section><h2>關鍵詞</h2><div class="tag-row">{tags}</div></section>
    <section><h2>自評清單</h2><ul class="checklist">{checks}</ul></section>
    <section><h2>作業</h2><div class="note">{esc(day["hw"])}</div></section>
    {close}
    <div class="pager">{prev}<a href="../{hub}">回 #{code} 首頁</a>{nxt}</div>
    <p class="footer">#{code} {esc(course["short"])} · Day {idx}/{n} · CHT 網路獵捕組／追蹤隊</p>
  </div>
</body>
</html>
'''

def d(title, sub, blurb, goals, schedule, concepts, acts, tags, check, hw, close=None):
    return dict(title=title, sub=sub, blurb=blurb, goals=goals, schedule=schedule,
                concepts=concepts, acts=acts, tags=tags, check=check, hw=hw, close=close)

def c(t, p=None, b=None, w=None):
    return {"t": t, "p": p or [], "b": b or [], "w": w}

def sched(*pairs):
    return list(pairs)

# ========== CONTENT ==========
# Helper to keep schedules consistent
AM = lambda a,b: [("上午 1", a), ("上午 2", b)]
PM = lambda a,b,c="複習關鍵詞與作業說明": [("下午 1", a), ("下午 2", b), ("收斂", c)]

def S(a1,a2,p1,p2,fin="關鍵詞複習 + 作業"):
    return [("上午 1", a1), ("上午 2", a2), ("下午 1", p1), ("下午 2", p2), ("收斂", fin)]

COURSES = []

# ---- #03 ----
COURSES.append(dict(
    code="03", short="SOC Fundamentals", folder="03-soc-fundamentals", hub="03-soc-fundamentals.html",
    level="foundational", next_hub="04-incident-response.html", next_label="#04 IR",
    days=[
        d("SOC 任務與營運模型", "監控範圍、服務目錄、與 NOC／IT／業務介面。", "監控範圍、服務目錄、介面。",
          ["說明 SOC 服務目錄與不在範圍", "畫出與 NOC／IT／IR／Hunt／CTI 介面", "理解 L1／L2／L3 與 SLA／升級矩陣", "定位獵捕／追蹤與 SOC 協作點"],
          S("SOC 價值與服務目錄", "分層與輪班模型", "介面 RACI", "SLA／升級矩陣練習"),
          [c("SOC 任務", b=["持續監控與分流", "初判與升級", "度量與回饋檢測／情報"], w="SOC 是第一道持續防線，不是 IR／Hunt 的替代。"),
           c("服務目錄", p=["寫清監控範圍、告警類型、時限、不處理項目，避免什麼都接。"]),
           c("分層", b=["L1 Playbook 分流", "L2 深度調查", "L3 專家／檢測／主題"], w="Hunt／CTI 多與 L2／L3 交手。"),
           c("介面失敗", b=["升級無門檻或過高", "Hunt 發現無人接手", "NOC／SOC 職責混淆"])],
          ["撰寫一頁服務目錄", "畫升級矩陣", "業務投訴角色扮演：邊界說明"],
          ["Service Catalog", "Tiering", "SLA", "RACI", "On-call"],
          ["能說 L1／L2 差異", "能列三個介面角色", "能解釋 SLA", "知 Hunt≠SOC加班"],
          "列出 5 種易誤升級告警，明日談資料品質時使用。"),
        d("資料來源與正規化", "Ingestion、解析、時間戳、資產對照。", "日誌管線與資產脈絡。",
          ["說明 ingestion→parse→normalize→enrich", "理解時間同步與資產對照影響", "指出資料缺口如何造成 FN／FP", "提出最低必要欄位概念"],
          S("資料管線與斷點", "解析與正規化", "NTP／時區／資產對照", "覆蓋率盤點練習"),
          [c("資料優先", p=["欄位不齊就無法調查，再多告警也無用。"]),
           c("正規化", b=["欄位統一", "嚴重度映射", "保留 raw 覆核"]),
           c("資產對照", p=["IP→主機→負責人→敏感度。"], w="Hunt／CTI 同樣靠覆蓋率。"),
           c("常見坑", b=["抽樣丟日誌", "時間漂移", "解析失敗", "重複 ingestion"])],
          ["畫日誌到告警路徑並標斷點", "設計登入事件最低欄位", "討論雲端／OT 日誌挑戰"],
          ["Ingestion", "Normalization", "NTP", "Asset Context", "Coverage"],
          ["能解釋正規化", "能舉時間戳錯誤後果", "能說明資產對照", "知 raw 為何重要"],
          "比較「搜尋」與「關聯規則」差異，準備 SIEM 日。"),
        d("SIEM 操作基礎", "搜尋、儀表板、工單串接。", "查詢思維與可重現性。",
          ["用時間窗＋實體樞紐調查", "理解儀表板用途與限制", "把結果轉成可重現工單", "善用儲存搜尋"],
          S("SIEM 心智模型", "查詢模式：篩選／統計／稀有", "儀表板與 Use Case", "工單證據連結"),
          [c("調查三軸", b=["時間窗", "實體樞紐", "行為類型"]),
           c("查詢思維", p=["先確認資料在不在，再深挖攻擊。"]),
           c("儀表板", p=["是入口不是唯一真相；小心忽略長尾。"]),
           c("可重現性", p=["查詢字串、時間範圍、事件 ID 必須可重跑。"], w="交接 Hunt／IR 靠這個建立信任。")],
          ["限時寫三步搜尋計畫", "改造噪音儀表板", "互評工單可續查性"],
          ["SIEM", "Pivot", "Dashboard", "Reproducibility"],
          ["能口述三軸", "能寫可重現步驟", "知儀表板限制", "能鏈到工單"],
          "寫 Severity 高但 Priority 低、以及相反各一例。"),
        d("告警分流與嚴重度", "Severity／Priority、淘汰噪音、留證據。", "分流決策。",
          ["區分嚴重度與優先級", "執行關閉／觀察／調查／升級", "快速處理仍留證據鏈", "把 FP 轉成調校回饋"],
          S("Severity vs Priority", "分流決策樹", "噪音淘汰與禁忌", "排隊告警實作"),
          [c("雙軸", b=["Severity＝危害本質", "Priority＝此刻插隊與否（資產／活躍／SLA）"]),
           c("分流結果", b=["FP 結案附理由", "Benign TP", "調查", "升級"]),
           c("證據最低限", p=["勿為速度刪原始連結與時間窗。"], w="錯結案比慢結案更傷。"),
           c("回饋檢測", p=["重複 FP 進調校隊列。"])],
          ["填決策樹", "10 則限時分流", "寫「不升級」標準句型"],
          ["Triage", "Severity", "Priority", "Alert Fatigue"],
          ["能區分雙軸", "能列四種結果", "知何時留證", "能提調校請求"],
          "預習網域／哈希／登入調查路徑各 5 行。"),
        d("常見告警類型實作（一）", "網域／哈希、異常登入、失敗驗證。", "網路與身分類。",
          ["完成網域／哈希 enrichment 與初判", "調查異常登入與噴灑／爆破", "寫移交摘要", "決策擋／監／升"],
          S("網域／URL 路徑", "哈希與沙箱摘要", "登入異常模式", "工單＋決策實作"),
          [c("網域", b=["首次見？誰查？代理分類？", "封鎖前評估誤殺"]),
           c("哈希", b=["盛行度、簽章、沙箱、內部命中"]),
           c("登入", b=["成敗序列", "來源罕見", "帳號類型", "MFA"]),
           c("決策", p=["IOC 命中≠入侵成功，要看後續行為。"], w="CTI 的 IOC 需配行為。")],
          ["各寫網域與登入工單", "討論誤封鎖後果", "設計失敗驗證門檻"],
          ["Domain Alert", "Hash", "Password Spray", "Enrichment"],
          ["能跑網域路徑", "能讀沙箱摘要", "能述噴灑特徵", "能寫摘要"],
          "預習程序樹與郵件威脅初判。"),
        d("常見告警類型實作（二）", "端點程序、腳本、常駐、郵件。", "端點與郵件類。",
          ["解讀程序樹與編碼腳本", "初判常駐告警", "處理釣魚／附件告警", "判斷隔離條件"],
          S("EDR 告警解剖", "腳本／LOLBins", "常駐與郵件", "郵件→端點串案"),
          [c("程序紅旗", b=["Office→腳本", "臨時路徑", "編碼參數"]),
           c("常駐", p=["先核對變更窗口與負責人。"]),
           c("郵件", b=["收件人、點擊後行為、CTI 主題比對"]),
           c("圍堵邊界", p=["單機隔離可在 L2；大範圍交 IR。"], w="SOC 要敢升也要敢在權限內止血。")],
          ["程序樹判讀接力", "郵件＋端點串案", "隔離前後檢查清單"],
          ["Process Tree", "LOLBins", "Persistence", "Phishing", "Isolation"],
          ["能指紅旗", "能初判常駐", "能串郵件端點", "知隔離邊界"],
          "列出 enrichment 內外部來源各 4 項。"),
        d("Enrichment 與情報串接", "TIP、沙箱、內部命中、多源驗證。", "情報進告警。",
          ["建立標準 enrichment 清單", "串 TIP／CTI 並標置信度", "用內部歷史判斷相關性", "避免單源定論"],
          S("Enrichment 順序", "外部情報陷阱", "TIP／Watchlist", "回饋 CTI 格式"),
          [c("順序", b=["資產／身分", "內部歷史", "威脅情報", "沙箱（必要時）"]),
           c("單源風險", p=["一個商業標籤不足以下封鎖令。"]),
           c("內部命中", p=["是否曾 FP？是否已事件化？"], w="SOC→CTI 最佳回饋。"),
           c("回寫", b=["有用／誤報／過期／需脈絡"])],
          ["寫三種告警 enrichment 卡", "衝突情報下筆練習", "設計回饋勾選表"],
          ["Enrichment", "TIP", "Corroboration", "Feedback"],
          ["能背順序", "能處理衝突", "能回饋 CTI", "不單標籤定案"],
          "列 5 項可自動 vs 必須人工步驟。"),
        d("Playbook 與自動化入門", "SOAR、護欄、變更管控。", "流程與自動。",
          ["執行簡易 Playbook", "區分可自動／必人工", "理解誤封鎖風險與護欄", "提出自動化候選"],
          S("Playbook 結構", "走讀 2 則 Playbook", "SOAR 風險", "候選＋護欄設計"),
          [c("好 Playbook", b=["進入條件", "決策點", "證據", "升級條件"]),
           c("護欄", p=["先建議後執行、白名單、回滾、審計。"]),
           c("變更", p=["Playbook 要版本、測試、擁有者。"], w="自動放大對也放大錯。")],
          ["改寫模糊 Playbook", "找 3 個不該自動步驟", "誤殺桌面推演"],
          ["Playbook", "SOAR", "Guardrails", "Change Control"],
          ["能執行 Playbook", "能辨不可自動", "能提護欄", "知版本管理"],
          "複習 MTTA／MTTR，想一個漏報回溯例。"),
        d("升級、交接與度量", "MTTA／MTTR、漏報回溯、RACI。", "升級與度量。",
          ["使用升級條件與交接包", "解釋 MTTA／MTTR 及濫用", "參與漏報回溯提問", "寫清 IR／Hunt／CTI RACI"],
          S("交接包模板", "好指標 vs 虛榮指標", "漏報回溯", "RACI 工作坊"),
          [c("交接包", b=["時間線", "實體", "已做動作", "未決", "下一步"]),
           c("度量", b=["MTTA／MTTR", "FP 率", "升級準確率"]),
           c("回溯", p=["沒資料？沒規則？沒人看？"], w="餵檢測工程與 Hunt。"),
           c("RACI", p=["避免雙主責或無主責。"])],
          ["寫給 IR 的交接包", "改虛榮指標", "漏報根因分類"],
          ["Escalation", "MTTA", "MTTR", "RACI"],
          ["能寫交接包", "能解釋度量", "能回溯提問", "能畫 RACI"],
          "複習分流／enrichment／升級，準備綜合演練。"),
        d("情境演練與複習", "告警到結案；移交 CTI／Hunt 摘要。", "綜合演練。",
          ["完成端到端流程", "產出 CTI／Hunt 摘要", "通過基礎測驗", "列出進 #04 缺口"],
          S("速複習", "測驗", "多告警情境演練", "移交發表＋銜接 #04", "完訓檢核"),
          [c("成功標準", b=["分流合理", "enrichment 完整", "可續查", "該升則升"]),
           c("給 Hunt", p=["假設、範圍、已查、資料缺口"]),
           c("給 CTI", p=["IOC／TTP、內部命中、情報問題"], w="SOC 是回饋節點。")],
          ["雙軌：結案＋升級", "互評摘要", "90 天協作練習清單"],
          ["End-to-End", "Handoff", "Quality Bar"],
          ["能端到端", "能寫兩種摘要", "知弱項", "清 #04 目標"],
          "預習應變生命週期；帶「SOC 何時變 IR」進 #04。",
          "本課完訓。持續用模擬告警練習思維。"),
    ]
))

from _gen_rest import COURSES_REST  # noqa: E402

COURSES.extend(COURSES_REST)


def update_hub(course: dict) -> None:
    hub_path = ROOT / course["hub"]
    if not hub_path.exists():
        print("MISSING HUB", hub_path)
        return
    text = hub_path.read_text(encoding="utf-8")
    links = []
    for i, day in enumerate(course["days"], 1):
        blurb = day.get("blurb") or day["sub"]
        links.append(
            f'        <a class="day" href="{course["folder"]}/day-{i:02d}.html" '
            f'style="text-decoration:none;color:inherit">'
            f'<div class="n">Day {i}</div><div><h3>{esc(day["title"])} →</h3>'
            f"<p>{esc(blurb)}</p></div></a>"
        )
    section = (
        "    <section>\n"
        "      <h2>每日詳細內容（點進查看）</h2>\n"
        '      <div class="note" style="margin-bottom:1rem">'
        "每日頁含：目標、時段安排、概念講解、課堂活動、關鍵詞、自評清單與作業。</div>\n"
        '      <div class="day-list">\n'
        + "\n".join(links)
        + "\n      </div>\n    </section>"
    )
    pattern = re.compile(r"    <section>\s*<h2>建議日程大綱</h2>.*?</section>", re.S)
    pattern2 = re.compile(r"    <section>\s*<h2>每日詳細內容（點進查看）</h2>.*?</section>", re.S)
    if pattern2.search(text):
        text = pattern2.sub(section, text, count=1)
    elif pattern.search(text):
        text = pattern.sub(section, text, count=1)
    else:
        text = text.replace(
            "    <section>\n      <h2>核心主題",
            section + "\n\n    <section>\n      <h2>核心主題",
            1,
        )
    day1 = f'{course["folder"]}/day-01.html'
    if day1 not in text:
        text = text.replace(
            'href="index.html">總覽</a>',
            f'href="index.html">總覽</a>\n        <a href="{day1}">從 Day 1 開始</a>',
            1,
        )
    hub_path.write_text(text, encoding="utf-8")


def main() -> None:
    total = 0
    for course in COURSES:
        folder = ROOT / course["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        for i, day in enumerate(course["days"], 1):
            path = folder / f"day-{i:02d}.html"
            path.write_text(render(course, day, i), encoding="utf-8")
            total += 1
        update_hub(course)
        print(f"OK #{course['code']} {len(course['days'])} days → {folder.name}")
    print(f"DONE {total} day pages, {len(COURSES)} courses")


if __name__ == "__main__":
    main()
